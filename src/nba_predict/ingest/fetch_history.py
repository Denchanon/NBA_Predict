"""Backfill past seasons into the database (Step 1.4).

Run: python -m nba_predict.ingest.fetch_history
     python -m nba_predict.ingest.fetch_history --first-season 2020 --last-season 2021

Safe to re-run: rows that already exist are skipped (ON CONFLICT DO NOTHING),
so if one season fails, run the script again and only the missing rows are added.
"""
import argparse
import datetime as dt
import logging
import time

import pandas as pd
import requests
from nba_api.stats.endpoints import leaguegamefinder
from nba_api.stats.static import teams as static_teams
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine

from nba_predict.db import get_engine

logger = logging.getLogger(__name__)

# First digit of SEASON_ID -> season_type. Codes left out are dropped:
# 1 preseason, 3 All-Star, 6 NBA Cup final (not counted in the standings).
SEASON_TYPES = {"2": "Regular Season", "4": "Playoffs", "5": "Play-In"}

# nba_api has no conference, and it has not changed for any team in these seasons.
EAST = {"ATL", "BOS", "BKN", "CHA", "CHI", "CLE", "DET", "IND",
        "MIA", "MIL", "NYK", "ORL", "PHI", "TOR", "WAS"}

# 2019-20 restart in the Orlando bubble: every game at one site, though MATCHUP
# still names a home team, so it cannot be detected from the data.
BUBBLE_START, BUBBLE_END = pd.Timestamp("2020-07-30"), pd.Timestamp("2020-10-11")

# nba_api column -> team_game_stats column. Raw counts only: percentages are derived later.
STAT_COLUMNS = {
    "MIN": "minutes", "PTS": "pts", "FGM": "fgm", "FGA": "fga", "FG3M": "fg3m", "FG3A": "fg3a",
    "FTM": "ftm", "FTA": "fta", "OREB": "oreb", "DREB": "dreb", "AST": "ast", "STL": "stl",
    "BLK": "blk", "TOV": "tov", "PF": "pf",
}

REQUEST_PAUSE_SECONDS = 2  # between seasons, so stats.nba.com does not block us
MAX_ATTEMPTS = 4


def season_string(start_year: int) -> str:
    """2024 -> '2024-25'."""
    return f"{start_year}-{(start_year + 1) % 100:02d}"


def current_season_start_year(today: dt.date | None = None) -> int:
    """A season starts in October: in December 2026 the current season is 2026-27."""
    today = today or dt.date.today()
    return today.year if today.month >= 10 else today.year - 1


# --- fetch -------------------------------------------------------------------

def fetch_season(season: str, date_from: dt.date | None = None) -> pd.DataFrame:
    """Raw LeagueGameFinder rows (one per team per game) for one season, e.g. '2024-25'.

    date_from limits the result to games on or after that date (used by the daily update).
    Retries with a growing wait when the API times out or returns a bad response.
    """
    params = {"season_nullable": season, "league_id_nullable": "00", "timeout": 60}
    if date_from is not None:
        params["date_from_nullable"] = date_from.strftime("%m/%d/%Y")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return leaguegamefinder.LeagueGameFinder(**params).get_data_frames()[0]
        except (requests.RequestException, ValueError, KeyError) as exc:
            if attempt == MAX_ATTEMPTS:
                raise
            wait = 5 * 2 ** (attempt - 1)  # 5, 10, 20 s
            logger.warning("%s: attempt %d/%d failed (%s), retrying in %ds",
                           season, attempt, MAX_ATTEMPTS, exc, wait)
            time.sleep(wait)


# --- transform ---------------------------------------------------------------

def home_abbr_from_matchup(matchup: str) -> str:
    """'BOS vs. LAL' -> 'BOS', 'LAL @ BOS' -> 'BOS'.

    Reading the home team from the text is needed because neutral-site games
    (Paris, Mexico City, NBA Cup in Las Vegas) show '@' on both teams' rows.
    """
    if " vs. " in matchup:
        return matchup.split(" vs. ")[0]
    return matchup.split(" @ ")[1]


def clean_rows(raw: pd.DataFrame) -> pd.DataFrame:
    """Keep finished NBA games of the season types we store, and add helper columns."""
    df = raw.copy()
    df["SEASON_TYPE"] = df["SEASON_ID"].str[0].map(SEASON_TYPES)
    df = df[df["SEASON_TYPE"].notna() & df["WL"].notna()]  # WL is empty while a game is in progress

    df["GAME_DATE"] = pd.to_datetime(df["GAME_DATE"])
    df["IS_HOME"] = df["TEAM_ABBREVIATION"] == df["MATCHUP"].map(home_abbr_from_matchup)
    df["HAS_VS"] = df["MATCHUP"].str.contains(" vs. ", regex=False)

    # A game must have exactly two rows, one home and one away; drop anything else.
    per_game = df.groupby("GAME_ID").agg(rows=("TEAM_ID", "size"), homes=("IS_HOME", "sum"))
    bad = per_game[(per_game["rows"] != 2) | (per_game["homes"] != 1)].index
    if len(bad):
        logger.warning("Dropping %d games without exactly one home and one away row: %s",
                       len(bad), list(bad)[:10])
        df = df[~df["GAME_ID"].isin(bad)]
    return df


def to_games_table(raw: pd.DataFrame, season: str) -> pd.DataFrame:
    """Two rows per game (one per team) -> one row per game, columns as in the games table."""
    df = clean_rows(raw)
    home = df[df["IS_HOME"]].set_index("GAME_ID")
    away = df[~df["IS_HOME"]].set_index("GAME_ID")
    neither_has_vs = ~df.groupby("GAME_ID")["HAS_VS"].any()

    games = pd.DataFrame({
        "season": season,
        "season_type": home["SEASON_TYPE"],
        "game_date": home["GAME_DATE"].dt.date,
        "home_team_id": home["TEAM_ID"],
        "away_team_id": away["TEAM_ID"],
        "home_pts": home["PTS"],
        "away_pts": away["PTS"],
    })
    in_bubble = home["GAME_DATE"].between(BUBBLE_START, BUBBLE_END)
    games["is_neutral"] = neither_has_vs.reindex(games.index) | in_bubble
    games["is_played"] = True
    return games.reset_index(names="game_id").sort_values(["game_date", "game_id"], ignore_index=True)


def to_team_stats_table(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per team per game, columns as in the team_game_stats table."""
    df = clean_rows(raw)
    stats = df[["GAME_ID", "TEAM_ID", *STAT_COLUMNS]].rename(
        columns={"GAME_ID": "game_id", "TEAM_ID": "team_id", **STAT_COLUMNS})
    return stats.reset_index(drop=True)


def teams_table() -> pd.DataFrame:
    """All 30 teams, columns as in the teams table."""
    teams = pd.DataFrame(static_teams.get_teams())
    return pd.DataFrame({
        "team_id": teams["id"],
        "abbreviation": teams["abbreviation"],
        "full_name": teams["full_name"],
        "conference": teams["abbreviation"].map(lambda a: "East" if a in EAST else "West"),
    })


# --- save --------------------------------------------------------------------

def insert_ignore(df: pd.DataFrame, table_name: str, key: list[str], engine: Engine | None = None) -> int:
    """INSERT ... ON CONFLICT (key) DO NOTHING. Returns the number of new rows."""
    if df.empty:
        return 0
    engine = engine or get_engine()
    table = Table(table_name, MetaData(), autoload_with=engine)
    # .tolist() turns numpy numbers into plain Python ints, which psycopg2 can send.
    records = [dict(zip(df.columns, row)) for row in df.astype(object).values.tolist()]
    stmt = insert(table).on_conflict_do_nothing(index_elements=key).returning(*[table.c[k] for k in key])
    with engine.begin() as conn:
        return len(conn.execute(stmt, records).all())


def save_teams(teams: pd.DataFrame, engine: Engine | None = None) -> int:
    return insert_ignore(teams, "teams", ["team_id"], engine)


def save_games(games: pd.DataFrame, engine: Engine | None = None) -> int:
    return insert_ignore(games, "games", ["game_id"], engine)


def save_team_stats(stats: pd.DataFrame, engine: Engine | None = None) -> int:
    """Run after save_games: each row's game_id must already be in games (foreign key)."""
    return insert_ignore(stats, "team_game_stats", ["game_id", "team_id"], engine)


def ingest_season(season: str, date_from: dt.date | None = None) -> tuple[int, int]:
    """Fetch, transform and save one season. Returns (new games, new stats rows)."""
    raw = fetch_season(season, date_from)
    new_games = save_games(to_games_table(raw, season))
    new_stats = save_team_stats(to_team_stats_table(raw))
    return new_games, new_stats


# --- main --------------------------------------------------------------------

def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    current = current_season_start_year()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--first-season", type=int, default=current - 9,
                        help="start year of the first season (default: 10 seasons back)")
    parser.add_argument("--last-season", type=int, default=current,
                        help="start year of the last season (default: the current one)")
    args = parser.parse_args()

    logger.info("teams: %d new", save_teams(teams_table()))

    failed = []
    for year in range(args.first_season, args.last_season + 1):
        season = season_string(year)
        try:
            new_games, new_stats = ingest_season(season)
            logger.info("%s: %d new games, %d new team stats rows", season, new_games, new_stats)
        except Exception:
            logger.exception("%s: failed, skipping (re-run later to fill it in)", season)
            failed.append(season)
        time.sleep(REQUEST_PAUSE_SECONDS)

    if failed:
        raise SystemExit(f"Failed seasons: {', '.join(failed)}. Re-run to fill them in.")
    logger.info("Done.")


if __name__ == "__main__":
    main()

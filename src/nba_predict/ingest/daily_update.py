"""Fetch only games newer than what is already stored (Step 1.5).

Run: python -m nba_predict.ingest.daily_update

Starts from the latest game date in the database, not from "yesterday", so a
gap of several days (or a whole off-season) is filled in one run.
"""
import datetime as dt
import logging
import time

from sqlalchemy import text
from sqlalchemy.engine import Engine

from nba_predict.db import get_engine
from nba_predict.ingest.fetch_history import (
    REQUEST_PAUSE_SECONDS,
    current_season_start_year,
    ingest_season,
    season_string,
)

logger = logging.getLogger(__name__)


def latest_game_date(engine: Engine | None = None) -> dt.date | None:
    """The most recent game_date of a played game, or None if the table is empty."""
    with (engine or get_engine()).connect() as conn:
        return conn.execute(text("SELECT MAX(game_date) FROM games WHERE is_played")).scalar_one()


def seasons_to_update(latest: dt.date, today: dt.date) -> list[str]:
    """Seasons from the one `latest` belongs to up to the current one.

    Usually just one, but after the off-season it also includes the new season.
    """
    first, last = current_season_start_year(latest), current_season_start_year(today)
    return [season_string(year) for year in range(first, last + 1)]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    latest = latest_game_date()
    if latest is None:
        raise SystemExit("No games in the database yet: run `python -m nba_predict.ingest.fetch_history` first.")

    # Start ON the latest date, not the day after: a game still in progress at the
    # last run was skipped then. Games already stored are ignored (ON CONFLICT DO NOTHING).
    logger.info("Latest game in the database: %s, fetching games from that date on", latest)
    total = 0
    for season in seasons_to_update(latest, dt.date.today()):
        new_games, new_stats = ingest_season(season, date_from=latest)
        logger.info("%s: %d new games, %d new team stats rows", season, new_games, new_stats)
        total += new_games
        time.sleep(REQUEST_PAUSE_SECONDS)

    logger.info("Done: %d new games, latest game is now %s", total, latest_game_date())


if __name__ == "__main__":
    main()

"""Backfill past seasons into the database (Step 1.4).

Run: python -m nba_predict.ingest.fetch_history
"""
import logging

import pandas as pd

logger = logging.getLogger(__name__)


def fetch_season(season: str) -> pd.DataFrame:
    """TODO: raw game rows for one season, e.g. season="2024-25".

    Hint: nba_api.stats.endpoints.leaguegamefinder.LeagueGameFinder
    Add time.sleep() between calls and retry on timeouts.
    """
    raise NotImplementedError


def to_games_table(raw: pd.DataFrame) -> pd.DataFrame:
    """TODO: turn two rows per game (one per team) into one row per game
    with home/away columns. Look at MATCHUP: 'vs.' = home, '@' = away.
    """
    raise NotImplementedError


def save_games(games: pd.DataFrame) -> int:
    """TODO: insert into the games table, skipping rows that already exist
    (INSERT ... ON CONFLICT DO NOTHING). Return the number of new rows.
    """
    raise NotImplementedError


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    # TODO: loop over ~10 seasons: fetch -> transform -> save
    raise NotImplementedError


if __name__ == "__main__":
    main()

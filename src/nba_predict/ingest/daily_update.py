"""Fetch only games newer than what is already stored (Step 1.5).

Run: python -m nba_predict.ingest.daily_update
"""
import logging

logger = logging.getLogger(__name__)


def latest_game_date():
    """TODO: return the most recent game_date in the games table."""
    raise NotImplementedError


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    # TODO: fetch games after latest_game_date() and save them,
    # reusing functions from fetch_history.py
    raise NotImplementedError


if __name__ == "__main__":
    main()

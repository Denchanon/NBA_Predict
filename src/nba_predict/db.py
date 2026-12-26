"""Database connection (Step 1.3).

Check the connection with: python -m nba_predict.db
"""
from functools import lru_cache

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from nba_predict.config import DATABASE_URL


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the shared SQLAlchemy engine for DATABASE_URL.

    The engine holds a connection pool, so it is created once and reused:
    every call returns the same object.
    """
    # pool_pre_ping tests a pooled connection before using it, so a connection
    # dropped by a Postgres restart is replaced instead of raising an error.
    return create_engine(DATABASE_URL, pool_pre_ping=True)


def load_played_games(engine: Engine | None = None) -> pd.DataFrame:
    """All played games in time order, with home_win (1 = home team won)."""
    query = """
        SELECT game_id, season, season_type, game_date, home_team_id, away_team_id,
               is_neutral, home_pts, away_pts, (home_pts > away_pts)::int AS home_win
        FROM games
        WHERE is_played
        ORDER BY game_date, game_id
    """
    games = pd.read_sql(query, engine or get_engine(), parse_dates=["game_date"])
    return games


def check_connection() -> None:
    """Run SELECT 1; raises if the database cannot be reached."""
    with get_engine().connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar_one() == 1


if __name__ == "__main__":
    check_connection()
    print(f"Connected to {get_engine().url.render_as_string(hide_password=True)}")

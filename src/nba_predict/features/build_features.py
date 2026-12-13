"""Build the model's training table (Step 2.3).

Every feature must use ONLY information available before tip-off.
"""
import pandas as pd


def add_elo(games: pd.DataFrame) -> pd.DataFrame:
    """TODO: walk games in date order; record each team's Elo BEFORE the game."""
    raise NotImplementedError


def add_rolling_form(games: pd.DataFrame, window: int = 10) -> pd.DataFrame:
    """TODO: average point differential over the last `window` games.

    Use .shift(1) before .rolling() so the current game is not included.
    """
    raise NotImplementedError


def add_rest_days(games: pd.DataFrame) -> pd.DataFrame:
    """TODO: days since each team's previous game, plus a back-to-back flag."""
    raise NotImplementedError


def build_training_table(games: pd.DataFrame) -> pd.DataFrame:
    """TODO: combine features as (home - away) differences, target = home_win."""
    raise NotImplementedError

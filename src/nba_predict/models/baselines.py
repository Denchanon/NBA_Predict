"""Simple baselines every model must beat (Steps 2.1–2.2)."""
import pandas as pd


def home_always_wins(games: pd.DataFrame) -> pd.Series:
    """TODO: predicted probability of a home win for every game.

    Hint: what probability should you use instead of exactly 1.0,
    so that log loss doesn't blow up?
    """
    raise NotImplementedError


def elo_only(games: pd.DataFrame) -> pd.Series:
    """TODO: home win probability from pre-game Elo ratings alone."""
    raise NotImplementedError

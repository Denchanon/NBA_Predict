"""Elo rating system, written from scratch (Step 2.2)."""

BASE_RATING = 1500
K = 20
HOME_ADVANTAGE = 100


def expected_score(rating_a: float, rating_b: float) -> float:
    """TODO: probability that A beats B.

    Formula: 1 / (1 + 10 ** ((rating_b - rating_a) / 400))
    """
    raise NotImplementedError


def update(home_rating: float, away_rating: float, home_won: bool) -> tuple[float, float]:
    """TODO: return (new_home_rating, new_away_rating) after one game.

    Remember to add HOME_ADVANTAGE to the home rating when computing
    the expected score.
    """
    raise NotImplementedError


def regress_to_mean(rating: float, keep: float = 0.75) -> float:
    """TODO: pull a rating toward BASE_RATING between seasons."""
    raise NotImplementedError

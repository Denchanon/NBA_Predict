"""Tests for the Elo module (Step 2.2). Remove the skip once elo.py is written."""
import pytest

pytestmark = pytest.mark.skip(reason="elo.py not implemented yet")

from nba_predict.features import elo


def test_equal_ratings_give_half():
    assert elo.expected_score(1500, 1500) == pytest.approx(0.5)


def test_stronger_team_is_favoured():
    assert elo.expected_score(1600, 1500) > 0.5


def test_total_rating_is_conserved():
    home, away = elo.update(1500, 1500, home_won=True)
    assert home + away == pytest.approx(3000)

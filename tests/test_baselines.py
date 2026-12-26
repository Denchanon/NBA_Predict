"""Tests for the home-always-wins baseline (Step 2.1) and score()."""
import math

import pandas as pd
import pytest

from nba_predict.models.baselines import home_always_wins, home_win_rate
from nba_predict.models.evaluate import score


def test_home_win_rate_is_share_of_home_wins():
    assert home_win_rate(pd.DataFrame({"home_win": [1, 1, 1, 0]})) == pytest.approx(0.75)


def test_same_probability_for_every_game():
    games = pd.DataFrame({"home_win": [1, 0, 1]}, index=[10, 11, 12])
    p = home_always_wins(games, 0.56)
    assert list(p.index) == [10, 11, 12]
    assert (p == 0.56).all()


@pytest.mark.parametrize("rate", [1.0, 0.5, 0.3])
def test_rejects_probabilities_that_do_not_pick_home_or_are_certain(rate):
    with pytest.raises(ValueError):
        home_always_wins(pd.DataFrame({"home_win": [1]}), rate)


def test_score_of_constant_prediction():
    m = score([1, 1, 1, 0], [0.75] * 4)
    assert m["accuracy"] == pytest.approx(0.75)
    assert m["brier"] == pytest.approx((3 * 0.25**2 + 0.75**2) / 4)
    assert m["log_loss"] == pytest.approx(-(3 * math.log(0.75) + math.log(0.25)) / 4)

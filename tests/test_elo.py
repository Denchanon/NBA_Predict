"""Tests for the Elo module (Step 2.2)."""
import pandas as pd
import pytest

from nba_predict.features import elo


def test_equal_ratings_give_half():
    assert elo.expected_score(1500, 1500) == pytest.approx(0.5)


def test_stronger_team_is_favoured():
    assert elo.expected_score(1600, 1500) > 0.5
    assert elo.expected_score(1600, 1500) + elo.expected_score(1500, 1600) == pytest.approx(1)


def test_total_rating_is_conserved():
    home, away = elo.update(1500, 1500, home_won=True)
    assert home + away == pytest.approx(3000)
    home, away = elo.update(1620, 1410, home_won=False, neutral=True)
    assert home + away == pytest.approx(3030)


def test_winner_gains_and_loser_loses():
    home, away = elo.update(1500, 1500, home_won=False)
    assert home < 1500 < away


def test_upset_moves_ratings_more_than_expected_win():
    favourite_wins, _ = elo.update(1700, 1400, home_won=True)
    underdog_wins, _ = elo.update(1400, 1700, home_won=True)
    assert underdog_wins - 1400 > favourite_wins - 1700 > 0


def test_home_advantage_and_neutral_site():
    assert elo.home_win_probability(1500, 1500) == pytest.approx(
        elo.expected_score(1500 + elo.HOME_ADVANTAGE, 1500))
    assert elo.home_win_probability(1500, 1500) > 0.5
    assert elo.home_win_probability(1500, 1500, neutral=True) == pytest.approx(0.5)


def test_regress_to_mean():
    assert elo.regress_to_mean(1700) == pytest.approx(1650)  # 0.75 * 1700 + 0.25 * 1500
    assert elo.regress_to_mean(1300) == pytest.approx(1350)
    assert elo.regress_to_mean(1500) == pytest.approx(1500)


def make_games(rows):
    cols = ["season", "game_date", "game_id", "home_team_id", "away_team_id", "is_neutral", "home_win"]
    games = pd.DataFrame(rows, columns=cols)
    games["game_date"] = pd.to_datetime(games["game_date"])
    return games


def test_pregame_ratings_use_only_earlier_games():
    games = make_games([
        ("2024-25", "2024-10-22", "g1", 1, 2, False, 1),
        ("2024-25", "2024-10-24", "g2", 2, 1, False, 1),
    ])
    r = elo.pregame_ratings(games)
    # first game: nobody has played, so both start at the base rating
    assert (r.loc[0, "home_elo"], r.loc[0, "away_elo"]) == (1500, 1500)
    # second game: ratings already include game 1 (team 1 won it) but not game 2
    team1_after_g1, team2_after_g1 = elo.update(1500, 1500, home_won=True)
    assert r.loc[1, "home_elo"] == pytest.approx(team2_after_g1)
    assert r.loc[1, "away_elo"] == pytest.approx(team1_after_g1)


def test_pregame_ratings_regress_between_seasons_and_keep_index():
    games = make_games([
        ("2024-25", "2025-04-10", "g1", 1, 2, False, 1),
        ("2025-26", "2025-10-21", "g2", 1, 2, False, 1),
    ]).set_axis([100, 200])
    r = elo.pregame_ratings(games)
    assert list(r.index) == [100, 200]
    team1_after_g1, _ = elo.update(1500, 1500, home_won=True)
    assert r.loc[200, "home_elo"] == pytest.approx(elo.regress_to_mean(team1_after_g1))

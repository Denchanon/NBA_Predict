"""Simple baselines every model must beat (Steps 2.1–2.2).

Run: python -m nba_predict.models.baselines
     python -m nba_predict.models.baselines --test-season 2024-25
"""
import argparse

import pandas as pd

from nba_predict.db import load_played_games
from nba_predict.models.evaluate import score


def home_win_rate(train_games: pd.DataFrame) -> float:
    """Share of games the home team won: the probability the baseline predicts."""
    return float(train_games["home_win"].mean())


def home_always_wins(games: pd.DataFrame, home_win_rate: float) -> pd.Series:
    """Home win probability for every game: the same number every time.

    It picks the home team in every game (so accuracy is the share of home wins),
    but predicts the historical home win rate (about 0.56) rather than 1.0: a
    certain prediction that turns out wrong gives an infinite log loss.
    """
    if not 0.5 < home_win_rate < 1:
        raise ValueError(f"home_win_rate must be between 0.5 and 1, got {home_win_rate}")
    return pd.Series(home_win_rate, index=games.index, name="p_home_win")


def elo_only(games: pd.DataFrame) -> pd.Series:
    """TODO: home win probability from pre-game Elo ratings alone."""
    raise NotImplementedError


def latest_complete_season(games: pd.DataFrame) -> str:
    """The most recent season that has playoff games, i.e. that has finished."""
    return games.loc[games["season_type"] == "Playoffs", "season"].max()


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the home-always-wins baseline")
    parser.add_argument("--test-season", help="default: the latest finished season")
    args = parser.parse_args()

    games = load_played_games()
    test_season = args.test_season or latest_complete_season(games)
    train = games[games["season"] < test_season]  # 'YYYY-YY' strings sort in time order
    test = games[games["season"] == test_season]

    rate = home_win_rate(train)
    metrics = score(test["home_win"], home_always_wins(test, rate))

    print(f"Train: {train['season'].min()} to {train['season'].max()} ({len(train)} games), "
          f"home win rate {rate:.3f}")
    print(f"Test:  {test_season} ({len(test)} games), home won {test['home_win'].mean():.3f}")
    print(f"Home always wins: log loss {metrics['log_loss']:.4f} | "
          f"Brier {metrics['brier']:.4f} | accuracy {metrics['accuracy']:.4f}")


if __name__ == "__main__":
    main()

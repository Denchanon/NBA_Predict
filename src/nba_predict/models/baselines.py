"""Simple baselines every model must beat (Steps 2.1–2.2).

Run: python -m nba_predict.models.baselines
     python -m nba_predict.models.baselines --test-season 2024-25
"""
import argparse

import pandas as pd

from nba_predict.db import load_played_games
from nba_predict.features.elo import pregame_ratings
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
    """Home win probability from pre-game Elo ratings alone.

    Pass every game from the first season on, not only the test season: the ratings
    need earlier seasons to warm up. Each game still uses only the games before it.
    """
    return pregame_ratings(games)["p_home_win"]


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
    # Elo runs over every game up to the end of the test season, then only test games are scored.
    elo_p = elo_only(games[games["season"] <= test_season])
    results = {
        "Home always wins": score(test["home_win"], home_always_wins(test, rate)),
        "Elo": score(test["home_win"], elo_p.loc[test.index]),
    }

    print(f"Train: {train['season'].min()} to {train['season'].max()} ({len(train)} games), "
          f"home win rate {rate:.3f}")
    print(f"Test:  {test_season} ({len(test)} games), home won {test['home_win'].mean():.3f}")
    for name, m in results.items():
        print(f"{name:<17} log loss {m['log_loss']:.4f} | Brier {m['brier']:.4f} | "
              f"accuracy {m['accuracy']:.4f}")


if __name__ == "__main__":
    main()

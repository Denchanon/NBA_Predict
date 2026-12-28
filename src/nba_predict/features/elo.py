"""Elo rating system, written from scratch (Step 2.2).

Every team has one number. Before a game the rating gap gives each team's chance
to win; after the game the winner takes points from the loser, more when the
result was a surprise. Between seasons ratings are pulled back toward the mean.
"""
import pandas as pd

BASE_RATING = 1500
K = 20
# Home teams win about 56% of games, which is a 400 * log10(0.56 / 0.44) ≈ 42 point edge.
# A grid search on 2024-25 (validation) agreed: 25-50 all score about the same, 100 is clearly worse.
HOME_ADVANTAGE = 40
SEASON_KEEP = 0.75


def expected_score(rating_a: float, rating_b: float) -> float:
    """Probability that A beats B: 0.5 for equal ratings, about 0.64 for a 100-point edge."""
    return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))


def home_win_probability(home_rating: float, away_rating: float, *, neutral: bool = False,
                         home_advantage: float = HOME_ADVANTAGE) -> float:
    """expected_score with the home team's edge added (none at a neutral site)."""
    edge = 0 if neutral else home_advantage
    return expected_score(home_rating + edge, away_rating)


def update(home_rating: float, away_rating: float, home_won: bool, *, neutral: bool = False,
           k: float = K, home_advantage: float = HOME_ADVANTAGE) -> tuple[float, float]:
    """(new_home_rating, new_away_rating) after one game.

    The home team gains k * (result - expected) and the away team loses exactly the
    same amount, so the two ratings always add up to the same total.
    """
    expected = home_win_probability(home_rating, away_rating, neutral=neutral,
                                    home_advantage=home_advantage)
    delta = k * (float(home_won) - expected)
    return home_rating + delta, away_rating - delta


def regress_to_mean(rating: float, keep: float = SEASON_KEEP) -> float:
    """Between seasons: keep `keep` of the rating's distance from BASE_RATING."""
    return keep * rating + (1 - keep) * BASE_RATING


def pregame_ratings(games: pd.DataFrame, *, k: float = K, home_advantage: float = HOME_ADVANTAGE,
                    keep: float = SEASON_KEEP) -> pd.DataFrame:
    """Each team's rating BEFORE every game, and the home win probability from them.

    `games` needs season, game_date, game_id, home_team_id, away_team_id, is_neutral
    and home_win. Games are walked in time order; a game's ratings are recorded
    before its result is applied, so no game ever sees its own outcome.
    Returns a DataFrame with the same index as `games`.
    """
    ratings: dict[int, float] = {}
    season = None
    rows = []
    ordered = games.sort_values(["game_date", "game_id"])
    for game in ordered.itertuples():
        if game.season != season:
            if season is not None:
                ratings = {team: regress_to_mean(r, keep) for team, r in ratings.items()}
            season = game.season

        home = ratings.get(game.home_team_id, BASE_RATING)
        away = ratings.get(game.away_team_id, BASE_RATING)
        p_home = home_win_probability(home, away, neutral=game.is_neutral,
                                      home_advantage=home_advantage)
        rows.append((game.Index, home, away, p_home))

        ratings[game.home_team_id], ratings[game.away_team_id] = update(
            home, away, game.home_win, neutral=game.is_neutral, k=k, home_advantage=home_advantage)

    out = pd.DataFrame(rows, columns=["index", "home_elo", "away_elo", "p_home_win"]).set_index("index")
    out.index.name = games.index.name
    return out.reindex(games.index)

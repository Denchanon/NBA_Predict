"""Monte Carlo season simulation (Step 3.2).

Run: python -m nba_predict.simulation.season_sim
"""
import numpy as np

N_SIMS = 10_000


def simulate_regular_season(current_wins: dict, remaining_games, win_prob, rng: np.random.Generator) -> dict:
    """TODO: play out the remaining games; return final wins per team."""
    raise NotImplementedError


def seed_conference(final_wins: dict, conference_teams: list) -> list:
    """TODO: rank teams by wins (simple tiebreak is fine to start)."""
    raise NotImplementedError


def simulate_play_in(seeds_7_to_10: list, win_prob, rng) -> tuple:
    """TODO: return the teams that become seeds 7 and 8."""
    raise NotImplementedError


def simulate_series(team_a, team_b, win_prob, rng) -> str:
    """TODO: best-of-7 — first to 4 wins."""
    raise NotImplementedError


def simulate_playoffs(east_seeds: list, west_seeds: list, win_prob, rng) -> str:
    """TODO: run the bracket and return the champion."""
    raise NotImplementedError


def run(n_sims: int = N_SIMS) -> dict:
    """TODO: repeat the whole season n_sims times; return % playoffs / finals / champion per team."""
    raise NotImplementedError


if __name__ == "__main__":
    run()

"""Tests for the transform step of fetch_history (Step 1.4). No network or database needed."""
import datetime as dt

import pandas as pd

from nba_predict.ingest import fetch_history as fh

BOS, LAL, IND, SAS = 1610612738, 1610612747, 1610612754, 1610612759


def row(game_id, season_id, date, team_id, abbr, matchup, pts, wl):
    stats = {col: 1 for col in fh.STAT_COLUMNS}
    stats.update(MIN=240, PTS=pts)
    return {"SEASON_ID": season_id, "GAME_ID": game_id, "GAME_DATE": date, "TEAM_ID": team_id,
            "TEAM_ABBREVIATION": abbr, "MATCHUP": matchup, "WL": wl, **stats}


RAW = pd.DataFrame([
    # normal regular-season game: LAL at BOS
    row("0022400001", "22024", "2024-10-22", BOS, "BOS", "BOS vs. LAL", 110, "W"),
    row("0022400001", "22024", "2024-10-22", LAL, "LAL", "LAL @ BOS", 100, "L"),
    # neutral site (Paris): '@' on both rows, SAS is the listed home team
    row("0022400633", "22024", "2025-01-25", SAS, "SAS", "IND @ SAS", 98, "L"),
    row("0022400633", "22024", "2025-01-25", IND, "IND", "IND @ SAS", 136, "W"),
    # preseason: dropped
    row("0012400001", "12024", "2024-10-04", BOS, "BOS", "BOS vs. LAL", 120, "W"),
    row("0012400001", "12024", "2024-10-04", LAL, "LAL", "LAL @ BOS", 90, "L"),
    # still in progress (no WL yet): dropped
    row("0022400002", "22024", "2024-10-23", LAL, "LAL", "LAL vs. BOS", 50, None),
    row("0022400002", "22024", "2024-10-23", BOS, "BOS", "BOS @ LAL", 48, None),
])


def test_one_row_per_game_with_home_and_away():
    games = fh.to_games_table(RAW, "2024-25").set_index("game_id")
    assert list(games.index) == ["0022400001", "0022400633"]
    first = games.loc["0022400001"]
    assert (first.home_team_id, first.away_team_id, first.home_pts, first.away_pts) == (BOS, LAL, 110, 100)
    assert first.season == "2024-25" and first.season_type == "Regular Season"
    assert first.game_date == dt.date(2024, 10, 22)
    assert first.is_played and not first.is_neutral


def test_neutral_site_game_uses_listed_home_team():
    paris = fh.to_games_table(RAW, "2024-25").set_index("game_id").loc["0022400633"]
    assert (paris.home_team_id, paris.away_team_id) == (SAS, IND)
    assert paris.is_neutral


def test_bubble_games_are_neutral():
    raw = pd.DataFrame([
        row("0021901231", "21919", "2020-07-30", BOS, "BOS", "BOS vs. LAL", 100, "W"),
        row("0021901231", "21919", "2020-07-30", LAL, "LAL", "LAL @ BOS", 90, "L"),
    ])
    assert fh.to_games_table(raw, "2019-20").is_neutral.all()


def test_team_stats_has_two_rows_per_kept_game():
    stats = fh.to_team_stats_table(RAW)
    assert len(stats) == 4
    assert set(stats.columns) == {"game_id", "team_id", *fh.STAT_COLUMNS.values()}
    assert not stats.duplicated(["game_id", "team_id"]).any()


def test_teams_table_has_15_per_conference():
    teams = fh.teams_table()
    assert len(teams) == 30
    assert teams.conference.value_counts().to_dict() == {"East": 15, "West": 15}


def test_season_helpers():
    assert fh.season_string(2024) == "2024-25"
    assert fh.season_string(2099) == "2099-00"
    assert fh.current_season_start_year(dt.date(2026, 12, 20)) == 2026
    assert fh.current_season_start_year(dt.date(2027, 3, 1)) == 2026

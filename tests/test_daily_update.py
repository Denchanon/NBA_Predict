"""Tests for daily_update (Step 1.5). No network or database needed."""
import datetime as dt

from nba_predict.ingest.daily_update import seasons_to_update


def test_same_season():
    assert seasons_to_update(dt.date(2026, 12, 19), dt.date(2026, 12, 26)) == ["2026-27"]


def test_gap_across_new_year_stays_in_one_season():
    assert seasons_to_update(dt.date(2026, 12, 28), dt.date(2027, 1, 3)) == ["2026-27"]


def test_after_off_season_includes_new_season():
    # last stored game was the Finals in June; a new season started in October
    assert seasons_to_update(dt.date(2026, 6, 15), dt.date(2026, 10, 25)) == ["2025-26", "2026-27"]

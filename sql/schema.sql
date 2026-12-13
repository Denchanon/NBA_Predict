-- Database schema for nba_predict.
-- Run with: docker compose exec -T db psql -U nba -d nba < sql/schema.sql
-- Safe to run more than once (IF NOT EXISTS).

-- One row per NBA team.
CREATE TABLE IF NOT EXISTS teams (
    team_id       INTEGER PRIMARY KEY,           -- NBA's own team id
    abbreviation  VARCHAR(3)  NOT NULL UNIQUE,   -- e.g. 'BOS'; lets the API accept short names
    full_name     TEXT        NOT NULL,          -- e.g. 'Boston Celtics'
    conference    VARCHAR(4)  NOT NULL           -- needed to seed the playoffs in the simulation
        CHECK (conference IN ('East', 'West'))
);

-- One row per game: both games already played and games still to come.
CREATE TABLE IF NOT EXISTS games (
    game_id       VARCHAR(10) PRIMARY KEY,       -- NBA's game id; re-running the pipeline can't create duplicates
    season        VARCHAR(7)  NOT NULL,          -- e.g. '2025-26'; split train/test by season, pick the season to simulate
    game_date     DATE        NOT NULL,          -- sort games in time order, compute rest days
    home_team_id  INTEGER     NOT NULL REFERENCES teams (team_id),
    away_team_id  INTEGER     NOT NULL REFERENCES teams (team_id),
    is_played     BOOLEAN     NOT NULL DEFAULT FALSE,  -- training uses TRUE, simulation uses FALSE
    home_pts      INTEGER,                       -- NULL until the game is played
    away_pts      INTEGER,                       -- NULL until the game is played

    CHECK (home_team_id <> away_team_id),
    -- a played game must have both scores; an upcoming game must have none
    CHECK (
        (is_played     AND home_pts IS NOT NULL AND away_pts IS NOT NULL) OR
        (NOT is_played AND home_pts IS NULL     AND away_pts IS NULL)
    )
);

-- The winner is not stored: it is derived from the scores (home_pts > away_pts).

CREATE INDEX IF NOT EXISTS idx_games_season_date ON games (season, game_date);

-- Step 1.2: design the schema yourself.
-- Run with: docker compose exec -T db psql -U nba -d nba < sql/schema.sql

-- TODO: teams
-- CREATE TABLE IF NOT EXISTS teams (
--     team_id      ...  PRIMARY KEY,
--     abbreviation ...,
--     full_name    ...,
--     conference   ...
-- );

-- TODO: games (one row per game)
-- home_team_id / away_team_id should reference teams(team_id)

-- TODO: team_game_stats (one row per team per game)
-- primary key: (game_id, team_id)

-- Later (Phase 3): schedule, odds_history

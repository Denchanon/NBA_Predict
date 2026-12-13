# NBA Predict

Daily-updating NBA championship odds: a data pipeline pulls game results, a model predicts each game's win probability, and a Monte Carlo simulation of the rest of the season turns those into each team's chance of winning the title, served through a REST API.

> 🚧 Work in progress. See [`task.md`](task.md) for the build plan.

## Architecture (planned)

```
nba_api ──► ingest ──► PostgreSQL ──► features (Elo, form, rest)
                                          │
                                          ▼
                       FastAPI ◄── odds ◄── Monte Carlo ◄── game model
```

## Project structure

```
nba_predict/
├── src/nba_predict/
│   ├── config.py           # settings from .env
│   ├── db.py               # database connection
│   ├── ingest/             # pull games from nba_api into Postgres
│   ├── features/           # Elo ratings, rolling form, rest days
│   ├── models/             # baselines, training, evaluation
│   ├── simulation/         # Monte Carlo season + playoff simulation
│   └── api/                # FastAPI app
├── sql/schema.sql          # database schema
├── notebooks/              # exploration
├── tests/                  # pytest
├── docker-compose.yml      # local Postgres
├── task.md                 # step-by-step build plan
└── NOTES.md                # learning log
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
cp .env.example .env
docker compose up -d
```

## Tech stack

Python · nba_api · PostgreSQL · SQLAlchemy · pandas · scikit-learn · FastAPI · Docker · GitHub Actions

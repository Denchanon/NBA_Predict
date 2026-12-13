"""Settings loaded from the .env file."""
import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://nba:nba@localhost:5432/nba")

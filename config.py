import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Database
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "api_graveyard")
    DB_USER = os.getenv("DB_USER", "graveyard_user")
    DB_PASS = os.getenv("DB_PASS", "yourpassword")
    DATABASE_URL = "postgresql+psycopg2://graveyard_user:Utkarsh%4031@127.0.0.1:9999/api_graveyard"

    # Scanning
    LOG_FILE_PATH = os.getenv("LOG_FILE_PATH", "data/sample_logs/access.log")
    REPO_PATH = os.getenv("REPO_PATH", "data/sample_repos/")

    # Cost engine (dollars per endpoint per month)
    COST_PER_ENDPOINT_PER_MONTH = 2.50


config = Config()
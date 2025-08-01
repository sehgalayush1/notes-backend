"""
Application Configuration.

This module holds the configuration settings for the application,
such as database URLs, secret keys, etc.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# --- Database Configuration ---
# PostgreSQL Configuration
# Load from environment variables with sensible defaults for local development

# Individual database configuration components
POSTGRES_USER = os.getenv("POSTGRES_USER", "notes_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "notes_password")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "notes_app")

# Build database URL from individual components
DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"


# --- Other Configurations (can be added later) ---
# API_V1_STR = "/api/v1"
# SECRET_KEY = "a_very_secret_key" # Should be loaded from environment
# ACCESS_TOKEN_EXPIRE_MINUTES = 30

class Settings:
    """
    Application settings class.
    Values are typically loaded from environment variables or have defaults.
    """
    PROJECT_NAME: str = "Notes API"
    DATABASE_URL: str = DATABASE_URL
    # API_V1_STR: str = API_V1_STR
    # SECRET_KEY: str = SECRET_KEY
    # ACCESS_TOKEN_EXPIRE_MINUTES: int = ACCESS_TOKEN_EXPIRE_MINUTES

settings = Settings()

# To use these settings in other parts of the application:
# from app.core.config import settings
# print(settings.DATABASE_URL)

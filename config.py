"""
config.py
Single Responsibility: load and expose application configuration only.
Nothing else in this app should read environment variables directly.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: str
    name: str
    user: str
    password: str


def get_db_config() -> DatabaseConfig:
    return DatabaseConfig(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        name=os.getenv("DB_NAME", "drivesmart_motors"),
        user=os.getenv("DB_USER", "drivesmart_admin"),
        password=os.getenv("DB_PASSWORD", ""),
    )


APP_TITLE = "DriveSmart Motors: Dealer Management System"
APP_ICON = "🚗"

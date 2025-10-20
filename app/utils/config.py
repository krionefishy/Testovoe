from pathlib import Path 
import yaml
import os


class Settings:
    DATABASE_URL: str = None
    LOGGING_LEVEL: str = "INFO"
    API_KEY: str


def setup_config(config_path: str = "config.yaml") -> Settings:
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    database = data.get("database", {})

    if not database:
        raise ValueError("Missing 'database' params")
    host = database.get("host", "localhost")
    port = database.get("port", 5432)
    user = database.get("user", "admin")
    password = database.get("password", "admin")
    db_name = database.get("database", "database_test")

    Settings.DATABASE_URL = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}"

    Settings.LOGGING_LEVEL = data.get("logging", {}).get("level", "INFO")
    if Settings.LOGGING_LEVEL not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
        Settings.LOGGING_LEVEL = "INFO"
    
    Settings.API_KEY = data.get("API", {}).get("key", "")
    if not Settings.API_KEY:
        raise ValueError("API key not found")
    
    return Settings
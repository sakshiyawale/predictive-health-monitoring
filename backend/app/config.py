"""Application configuration."""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """App settings from env."""

    app_name: str = "Predictive Health Monitoring API"
    debug: bool = False
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "health_monitoring"
    # Data paths: use DATA_DIR env (e.g. /data in Docker) or project_root/data
    data_dir: str = ""
    model_dir: str = "app/ml/checkpoints"
    # LSTM
    lstm_seq_len: int = 24
    lstm_epochs: int = 20
    lstm_hidden: int = 64

    class Config:
        env_file = ".env"
        env_prefix = ""  # MONGODB_URI etc. without prefix
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings(
        mongodb_uri=os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        mongodb_db=os.getenv("MONGODB_DB", "health_monitoring"),
        data_dir=os.getenv("DATA_DIR", ""),
    )

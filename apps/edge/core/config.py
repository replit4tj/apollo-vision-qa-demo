"""Configuration management."""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""

    # App
    app_name: str = "dotmark-qa-edge"
    debug: bool = Field(default=False, env="DEBUG")

    # Paths
    base_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    config_dir: Path = Field(default_factory=lambda: Path("./configs"))
    data_dir: Path = Field(default_factory=lambda: Path("./data"))
    static_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "static")

    # Database
    database_url: str = "sqlite:///./dotmark_qa.db"

    # Camera
    camera_config_path: str = "./configs/camera.yaml"

    # Profiles
    profiles_config_path: str = "./configs/profiles.yaml"

    # API
    cors_origins: list = ["*"]

    # Storage
    capture_dir: str = "data/captures"
    overlay_dir: str = "apps/edge/static/overlays"

    # Mock PLC
    plc_webhook_url: Optional[str] = "http://localhost:9090/result"
    plc_enabled: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Ensure directories exist
settings.static_dir.mkdir(parents=True, exist_ok=True)
(settings.static_dir / "overlays").mkdir(parents=True, exist_ok=True)
Path(settings.capture_dir).mkdir(parents=True, exist_ok=True)

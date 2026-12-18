"""Configuration handling for the KDP metadata organizer."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from typing import Optional

DEFAULT_CONFIG_NAME = "config.json"
DEFAULT_DATA_NAME = "data.json"


@dataclass
class Config:
    """User configuration: endpoint and safety defaults."""

    endpoint: Optional[str] = None
    dry_run: bool = True
    data_dir: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Config":
        return Config(
            endpoint=data.get("endpoint"),
            dry_run=bool(data.get("dry_run", True)),
            data_dir=data.get("data_dir", ""),
        )


def default_app_dir() -> str:
    """Return the platform-appropriate application data directory."""
    home = os.path.expanduser("~")
    return os.path.join(home, ".kdp-meta")


def config_path(app_dir: str) -> str:
    return os.path.join(app_dir, DEFAULT_CONFIG_NAME)


def data_path(app_dir: str) -> str:
    return os.path.join(app_dir, DEFAULT_DATA_NAME)


def load_config(app_dir: str) -> Config:
    """Load config from disk, returning defaults if missing or invalid."""
    path = config_path(app_dir)
    if not os.path.exists(path):
        return Config(data_dir=app_dir)
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            return Config(data_dir=app_dir)
        return Config.from_dict(data)
    except (json.JSONDecodeError, OSError):
        return Config(data_dir=app_dir)


def save_config(config: Config) -> None:
    """Persist config to disk, creating the app directory as needed."""
    app_dir = config.data_dir or default_app_dir()
    os.makedirs(app_dir, exist_ok=True)
    path = config_path(app_dir)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(config.to_dict(), handle, indent=2)

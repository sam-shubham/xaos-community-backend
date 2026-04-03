from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


def _load_env() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.environ.get("APP_NAME", "xaos-community")
    app_env: str = os.environ.get("APP_ENV", "development")
    database_path: str = os.environ.get("FASTAPI_DATABASE_PATH", "./fastapi_dev.db")
    auth_secret: str = os.environ.get("AUTH_SECRET", "change-this-dev-secret")
    access_token_ttl_hours: int = int(os.environ.get("ACCESS_TOKEN_TTL_HOURS", "168"))


settings = Settings()

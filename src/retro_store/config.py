"""Carga y valida la configuracion desde variables de entorno.

Ningun secreto vive en el codigo: todo entra por .env (local) o por
GitHub Secrets (ejecucion automatica).
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


class ConfigError(RuntimeError):
    """Falta una variable de entorno obligatoria."""


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigError(
            f"Falta la variable de entorno {name}. "
            "Revisa tu archivo .env (ver .env.example)."
        )
    return value


def _flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name, str(default)).strip().lower()
    return raw in {"1", "true", "yes", "si"}


@dataclass(frozen=True)
class Settings:
    database_url: str
    dry_run: bool
    log_level: str

    @classmethod
    def load(cls) -> "Settings":
        return cls(
            database_url=_required("DATABASE_URL"),
            dry_run=_flag("DRY_RUN", default=True),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )

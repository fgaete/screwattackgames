"""Estructuras de dominio. Sin ORM: el esquema vive en migrations/."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Item:
    """Una unidad fisica del inventario."""

    id: int
    sku: str
    category: str
    title: str
    condition: str
    platform: str | None = None
    completeness: str | None = None
    region: str | None = None
    tested_working: bool = False
    notes: str | None = None
    list_price_clp: int | None = None
    status: str = "borrador"
    cover_url: str | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Item":
        """Construye un Item desde una fila de la base de datos."""
        campos = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in row.items() if k in campos})


@dataclass(frozen=True)
class PublishResult:
    """Resultado de intentar publicar un item en un canal."""

    ok: bool
    external_id: str | None = None
    external_url: str | None = None
    error: str | None = None

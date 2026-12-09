"""Interfaz comun de los publicadores.

Agregar un canal nuevo (Shopify, eBay, otro marketplace) significa escribir
una clase nueva aqui dentro. El nucleo del pipeline no cambia.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Item, PublishResult


class Publisher(ABC):
    """Publica un item en un canal."""

    #: valor del enum `channel` en la base de datos
    channel: str

    def __init__(self, dry_run: bool = True) -> None:
        self.dry_run = dry_run

    @abstractmethod
    def publish(self, item: Item) -> PublishResult:
        """Publica el item y devuelve el id externo del aviso o post."""

    @abstractmethod
    def close(self, external_id: str) -> PublishResult:
        """Cierra o pausa la publicacion cuando el item se vende."""

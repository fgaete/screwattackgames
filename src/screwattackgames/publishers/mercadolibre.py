"""Publicador de mercadolibre.

PENDIENTE: implementar contra la API. Las credenciales se leen de la
configuracion; nunca van en el codigo.
"""

from __future__ import annotations

from ..models import Item, PublishResult
from .base import Publisher


class MercadolibrePublisher(Publisher):
    channel = "mercadolibre"

    def publish(self, item: Item) -> PublishResult:
        raise NotImplementedError("Pendiente: fase de integracion con mercadolibre")

    def close(self, external_id: str) -> PublishResult:
        raise NotImplementedError("Pendiente: fase de integracion con mercadolibre")

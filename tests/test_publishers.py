"""Los publicadores deben cumplir la interfaz comun."""

import pytest

from screwattackgames.publishers.base import Publisher
from screwattackgames.publishers.facebook import FacebookPublisher
from screwattackgames.publishers.instagram import InstagramPublisher
from screwattackgames.publishers.mercadolibre import MercadolibrePublisher

TODOS = [MercadolibrePublisher, InstagramPublisher, FacebookPublisher]


@pytest.mark.parametrize("clase", TODOS)
def test_implementa_la_interfaz(clase):
    assert issubclass(clase, Publisher)


@pytest.mark.parametrize("clase", TODOS)
def test_declara_su_canal(clase):
    assert clase.channel in {"mercadolibre", "instagram", "facebook"}


def test_los_canales_no_se_repiten():
    canales = [c.channel for c in TODOS]
    assert len(canales) == len(set(canales))

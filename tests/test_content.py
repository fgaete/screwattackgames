"""Tests de la generacion de titulos y textos."""

from screwattackgames.content import ML_TITLE_MAX, hashtags, ml_description, ml_title, social_caption
from screwattackgames.models import Item


def item(**kwargs) -> Item:
    base = dict(
        id=1,
        sku="SNES-0001",
        category="juego",
        title="Super Mario World",
        condition="excelente",
        platform="SNES",
    )
    base.update(kwargs)
    return Item(**base)


def test_titulo_incluye_plataforma():
    assert "SNES" in ml_title(item())


def test_titulo_marca_probado_solo_si_corresponde():
    assert "Probado" in ml_title(item(tested_working=True))
    assert "Probado" not in ml_title(item(tested_working=False))


def test_titulo_respeta_el_limite_sin_cortar_palabras():
    largo = item(title="Coleccion completa de juegos clasicos de consola retro edicion especial")
    titulo = ml_title(largo)
    assert len(titulo) <= ML_TITLE_MAX
    assert not titulo.endswith(" ")


def test_descripcion_declara_si_fue_probado():
    assert "No probado" in ml_description(item(tested_working=False))
    assert "Probado y funcionando" in ml_description(item(tested_working=True))


def test_caption_formatea_precio_en_pesos():
    assert "$1.500.000" in social_caption(item(list_price_clp=1_500_000))


def test_hashtags_derivan_de_la_plataforma():
    assert "#snes" in hashtags(item())
    assert "#gameboycolor" in hashtags(item(platform="Game Boy Color"))


def test_sin_plataforma_no_rompe():
    sin = item(platform=None)
    assert ml_title(sin) == "Super Mario World"
    assert "#retro" in hashtags(sin)

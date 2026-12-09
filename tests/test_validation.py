"""Tests de la validacion de filas del inventario."""

from screwattackgames.ingest.validation import validar_filas


def fila(**kwargs) -> dict:
    base = {
        "sku": "SNES-0001",
        "categoria": "juego",
        "plataforma": "SNES",
        "titulo": "Super Mario World",
        "condicion": "excelente",
        "completitud": "con caja",
        "region": "NTSC-U",
        "probado": "si",
        "notas": "",
        "precio_clp": "25000",
        "estado": "listo",
    }
    base.update(kwargs)
    return base


def test_fila_completa_es_valida():
    validas, errores = validar_filas([fila()])
    assert errores == []
    assert validas[0]["sku"] == "SNES-0001"
    assert validas[0]["list_price_clp"] == 25000
    assert validas[0]["tested_working"] is True


def test_normaliza_espacios_y_mayusculas():
    validas, _ = validar_filas([fila(sku="  snes-0002  ", condicion="  Excelente  ")])
    assert validas[0]["sku"] == "SNES-0002"
    assert validas[0]["condition"] == "excelente"


def test_precio_con_puntos_y_simbolo():
    validas, _ = validar_filas([fila(precio_clp="$25.000")])
    assert validas[0]["list_price_clp"] == 25000


def test_precio_vacio_queda_nulo():
    validas, _ = validar_filas([fila(precio_clp="")])
    assert validas[0]["list_price_clp"] is None


def test_estado_vacio_es_borrador():
    validas, _ = validar_filas([fila(estado="")])
    assert validas[0]["status"] == "borrador"


def test_filas_vacias_se_ignoran():
    vacia = {k: "" for k in fila()}
    validas, errores = validar_filas([vacia, fila()])
    assert len(validas) == 1
    assert errores == []


def test_detecta_sku_duplicado():
    _, errores = validar_filas([fila(), fila()])
    assert len(errores) == 1
    assert "duplicado" in errores[0].motivo


def test_rechaza_condicion_invalida():
    _, errores = validar_filas([fila(condicion="impecable")])
    assert "condicion" in errores[0].motivo


def test_rechaza_sku_con_formato_malo():
    _, errores = validar_filas([fila(sku="snes 1")])
    assert "formato" in errores[0].motivo


def test_rechaza_titulo_faltante():
    _, errores = validar_filas([fila(titulo="")])
    assert "obligatorias" in errores[0].motivo


def test_rechaza_precio_no_numerico():
    _, errores = validar_filas([fila(precio_clp="conversable")])
    assert "precio_clp" in errores[0].motivo


def test_junta_todos_los_errores_de_una_vez():
    _, errores = validar_filas(
        [fila(sku="MAL 1"), fila(sku="SNES-0003", condicion="rara")]
    )
    assert len(errores) == 2


def test_el_numero_de_fila_apunta_a_la_planilla():
    # la fila 1 es el encabezado, asi que la primera de datos es la 2
    _, errores = validar_filas([fila(titulo="")])
    assert errores[0].numero == 2


def test_opcionales_vacios_quedan_nulos():
    validas, _ = validar_filas([fila(plataforma="", region="", notas="")])
    assert validas[0]["platform"] is None
    assert validas[0]["region"] is None

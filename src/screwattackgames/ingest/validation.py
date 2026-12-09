"""Validacion y normalizacion de filas de inventario.

Logica pura: no toca red ni base de datos. Recibe filas crudas (como las
entrega la planilla) y devuelve filas limpias mas la lista de errores.

La planilla es de humanos: va a traer espacios de mas, mayusculas
inconsistentes, precios con puntos y celdas vacias. Eso se normaliza aqui,
antes de que llegue a la base de datos.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

CONDICIONES = {"nuevo", "excelente", "bueno", "regular", "para_repuestos"}
ESTADOS = {"borrador", "listo", "publicado", "reservado", "vendido", "descartado"}
CATEGORIAS = {"consola", "juego", "accesorio", "otro"}

SKU_PATRON = re.compile(r"^[A-Z0-9]+-[A-Z0-9-]+$")

# Nombre de columna en la planilla -> nombre de campo interno
COLUMNAS = {
    "sku": "sku",
    "categoria": "category",
    "plataforma": "platform",
    "titulo": "title",
    "condicion": "condition",
    "completitud": "completeness",
    "region": "region",
    "probado": "tested_working",
    "notas": "notes",
    "precio_clp": "list_price_clp",
    "estado": "status",
}

OBLIGATORIAS = {"sku", "categoria", "titulo", "condicion"}

_VERDADEROS = {"si", "sí", "s", "true", "1", "x", "yes"}
_FALSOS = {"", "no", "n", "false", "0"}


@dataclass(frozen=True)
class FilaInvalida:
    """Una fila que no se puede cargar, con el motivo."""

    numero: int
    sku: str
    motivo: str

    def __str__(self) -> str:
        etiqueta = self.sku or "(sin sku)"
        return f"fila {self.numero} [{etiqueta}]: {self.motivo}"


def validar_filas(
    filas: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[FilaInvalida]]:
    """Valida todas las filas. Devuelve (validas, errores).

    Nunca lanza excepcion por datos malos: junta los errores para que el
    usuario pueda corregir toda la planilla de una vez, en vez de
    descubrir un problema por ejecucion.
    """
    validas: list[dict[str, Any]] = []
    errores: list[FilaInvalida] = []
    vistos: dict[str, int] = {}

    for indice, cruda in enumerate(filas, start=2):  # fila 1 = encabezados
        if _vacia(cruda):
            continue

        sku_crudo = _texto(cruda.get("sku")) or ""
        try:
            limpia = _validar_fila(cruda)
        except ValueError as exc:
            errores.append(FilaInvalida(indice, sku_crudo, str(exc)))
            continue

        sku = limpia["sku"]
        if sku in vistos:
            errores.append(
                FilaInvalida(indice, sku, f"sku duplicado (ya esta en la fila {vistos[sku]})")
            )
            continue

        vistos[sku] = indice
        validas.append(limpia)

    return validas, errores


def _validar_fila(cruda: dict[str, Any]) -> dict[str, Any]:
    faltantes = [c for c in OBLIGATORIAS if not _texto(cruda.get(c))]
    if faltantes:
        raise ValueError(f"faltan columnas obligatorias: {', '.join(sorted(faltantes))}")

    limpia: dict[str, Any] = {}
    for columna, campo in COLUMNAS.items():
        limpia[campo] = _texto(cruda.get(columna))

    limpia["sku"] = limpia["sku"].upper()
    if not SKU_PATRON.match(limpia["sku"]):
        raise ValueError(
            f"sku '{limpia['sku']}' no tiene el formato esperado (ej: SNES-0001)"
        )

    limpia["category"] = _de_conjunto(limpia["category"], CATEGORIAS, "categoria")
    limpia["condition"] = _de_conjunto(limpia["condition"], CONDICIONES, "condicion")
    limpia["status"] = (
        _de_conjunto(limpia["status"], ESTADOS, "estado") if limpia["status"] else "borrador"
    )
    limpia["tested_working"] = _booleano(limpia["tested_working"])
    limpia["list_price_clp"] = _precio(limpia["list_price_clp"])

    for opcional in ("platform", "completeness", "region", "notes"):
        limpia[opcional] = limpia[opcional] or None

    return limpia


def _vacia(cruda: dict[str, Any]) -> bool:
    return not any(_texto(v) for v in cruda.values())


def _texto(valor: Any) -> str:
    if valor is None:
        return ""
    return str(valor).strip()


def _de_conjunto(valor: str, permitidos: set[str], etiqueta: str) -> str:
    normalizado = valor.lower().replace(" ", "_")
    if normalizado not in permitidos:
        raise ValueError(
            f"{etiqueta} '{valor}' no es valida. Opciones: {', '.join(sorted(permitidos))}"
        )
    return normalizado


def _booleano(valor: str) -> bool:
    normalizado = valor.lower()
    if normalizado in _VERDADEROS:
        return True
    if normalizado in _FALSOS:
        return False
    raise ValueError(f"probado '{valor}' no se entiende. Usa si o no")


def _precio(valor: str) -> int | None:
    if not valor:
        return None
    limpio = valor.replace("$", "").replace(".", "").replace(" ", "").replace(",", "")
    if not limpio.isdigit():
        raise ValueError(f"precio_clp '{valor}' no es un numero entero")
    precio = int(limpio)
    if precio <= 0:
        raise ValueError("precio_clp debe ser mayor que cero")
    return precio

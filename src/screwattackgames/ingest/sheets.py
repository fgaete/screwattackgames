"""Lee el inventario desde Google Sheets."""

from __future__ import annotations

from typing import Any

import gspread
from google.oauth2.service_account import Credentials

from ..config import Settings

ALCANCES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]


def leer_filas(settings: Settings) -> list[dict[str, Any]]:
    """Devuelve las filas de la planilla como diccionarios.

    La primera fila de la hoja se usa como encabezado. Los nombres de
    columna se normalizan a minusculas y sin espacios, para que la
    planilla tolere 'Precio CLP' o 'precio_clp' indistintamente.
    """
    credenciales = Credentials.from_service_account_file(
        settings.google_service_account_file, scopes=ALCANCES
    )
    cliente = gspread.authorize(credenciales)
    hoja = cliente.open_by_key(settings.google_sheets_id).worksheet(
        settings.google_sheets_tab
    )

    valores = hoja.get_all_values()
    if not valores:
        return []

    encabezados = [_normalizar(c) for c in valores[0]]
    return [dict(zip(encabezados, fila)) for fila in valores[1:]]


def _normalizar(columna: str) -> str:
    limpia = columna.strip().lower().replace(" ", "_")
    for con, sin in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        limpia = limpia.replace(con, sin)
    return limpia

"""Carga el inventario desde Google Sheets hacia Postgres.

Uso:
    python scripts/import_inventory.py            # valida y carga
    python scripts/import_inventory.py --dry-run  # solo valida, no escribe

Si alguna fila tiene errores, no se carga nada: primero corriges la
planilla y vuelves a ejecutar.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from screwattackgames.config import ConfigError, Settings  # noqa: E402
from screwattackgames.db import connection, pipeline_run  # noqa: E402
from screwattackgames.ingest.repository import sincronizar  # noqa: E402
from screwattackgames.ingest.sheets import leer_filas  # noqa: E402
from screwattackgames.ingest.validation import validar_filas  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="valida la planilla sin escribir en la base de datos",
    )
    args = parser.parse_args()

    try:
        settings = Settings.load()
        settings.require_google()
    except ConfigError as exc:
        print(f"[FALLA] {exc}")
        return 1

    print(f"Leyendo hoja '{settings.google_sheets_tab}'...")
    try:
        crudas = leer_filas(settings)
    except Exception as exc:
        print(f"[FALLA] no se pudo leer la planilla: {exc}")
        return 1

    validas, errores = validar_filas(crudas)
    print(f"{len(crudas)} filas leidas, {len(validas)} validas, {len(errores)} con error")

    if errores:
        print("\nCorrige estas filas en la planilla:")
        for error in errores:
            print(f"  - {error}")
        return 1

    if not validas:
        print("No hay filas que cargar.")
        return 0

    if args.dry_run:
        print("\n--dry-run: la planilla esta correcta, no se escribio nada.")
        return 0

    with connection(settings) as conn:
        with pipeline_run(conn, "import_inventory") as detalle:
            resumen = sincronizar(conn, validas)
            detalle["filas"] = len(validas)
            detalle["insertados"] = resumen.insertados
            detalle["actualizados"] = resumen.actualizados

    print(f"\nListo: {resumen}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

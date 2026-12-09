"""Verifica que el entorno quedo bien configurado.

Uso:
    python scripts/check_setup.py

Comprueba que .env existe, que la conexion a Postgres funciona y que las
tablas de la migracion estan creadas.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from screwattackgames.config import ConfigError, Settings  # noqa: E402
from screwattackgames.db import connection  # noqa: E402

TABLAS_ESPERADAS = {"items", "item_images", "listings", "sales", "pipeline_runs"}


def main() -> int:
    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"[FALLA] {exc}")
        return 1
    print("[OK] configuracion cargada")
    print(f"      DRY_RUN = {settings.dry_run}")

    try:
        with connection(settings) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT version()")
                version = cur.fetchone()["version"]
                cur.execute(
                    """
                    SELECT table_name FROM information_schema.tables
                     WHERE table_schema = 'public'
                    """
                )
                encontradas = {r["table_name"] for r in cur.fetchall()}
    except Exception as exc:
        print(f"[FALLA] no se pudo conectar a la base de datos: {exc}")
        return 1

    print(f"[OK] conectado a {version.split(',')[0]}")

    faltantes = TABLAS_ESPERADAS - encontradas
    if faltantes:
        print(f"[FALLA] faltan tablas: {', '.join(sorted(faltantes))}")
        print("        aplica migrations/001_initial_schema.sql en Supabase")
        return 1

    print(f"[OK] {len(TABLAS_ESPERADAS)} tablas presentes")
    print("\nEntorno listo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Escribe el inventario validado en Postgres."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import psycopg

# Estados en los que la planilla todavia manda. Una vez publicado o vendido,
# el estado lo controla el pipeline y la planilla no puede revertirlo.
ESTADOS_EDITABLES = ("borrador", "listo")

CAMPOS = (
    "sku", "category", "platform", "title", "condition", "completeness",
    "region", "tested_working", "notes", "list_price_clp", "status",
)


@dataclass
class Resumen:
    insertados: int = 0
    actualizados: int = 0
    omitidos: int = 0

    def __str__(self) -> str:
        return (
            f"{self.insertados} nuevos, {self.actualizados} actualizados, "
            f"{self.omitidos} sin cambios de estado permitidos"
        )


def sincronizar(conn: psycopg.Connection, filas: list[dict[str, Any]]) -> Resumen:
    """Inserta o actualiza items segun su sku.

    Todo ocurre en una sola transaccion: si algo falla a mitad de camino,
    la base queda como estaba.
    """
    resumen = Resumen()

    with conn.cursor() as cur:
        for fila in filas:
            cur.execute("SELECT id, status FROM items WHERE sku = %s", (fila["sku"],))
            existente = cur.fetchone()

            if existente is None:
                cur.execute(
                    f"""
                    INSERT INTO items ({", ".join(CAMPOS)})
                    VALUES ({", ".join("%s" for _ in CAMPOS)})
                    """,
                    tuple(fila[c] for c in CAMPOS),
                )
                resumen.insertados += 1
                continue

            editable = existente["status"] in ESTADOS_EDITABLES
            if not editable:
                resumen.omitidos += 1

            descriptivos = [c for c in CAMPOS if c not in ("sku", "status")]
            asignaciones = ", ".join(f"{c} = %s" for c in descriptivos)
            valores: list[Any] = [fila[c] for c in descriptivos]

            if editable:
                asignaciones += ", status = %s"
                valores.append(fila["status"])

            valores.append(existente["id"])
            cur.execute(f"UPDATE items SET {asignaciones} WHERE id = %s", tuple(valores))
            resumen.actualizados += 1

    conn.commit()
    return resumen

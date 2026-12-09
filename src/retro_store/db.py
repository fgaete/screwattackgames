"""Acceso a Postgres y registro de ejecuciones del pipeline."""

from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg.rows import dict_row

from .config import Settings


@contextmanager
def connection(settings: Settings) -> Iterator[psycopg.Connection]:
    """Abre una conexion y la cierra siempre, incluso si algo falla."""
    # prepare_threshold=None desactiva los prepared statements: el pooler de
    # Supabase en modo transaccion no los soporta y fallan tras varias queries.
    conn = psycopg.connect(
        settings.database_url,
        row_factory=dict_row,
        prepare_threshold=None,
    )
    try:
        yield conn
    finally:
        conn.close()


def fetch_items_ready(conn: psycopg.Connection) -> list[dict[str, Any]]:
    """Items marcados como listos para publicar."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT i.*,
                   (SELECT url FROM item_images
                     WHERE item_id = i.id
                     ORDER BY is_cover DESC, position ASC
                     LIMIT 1) AS cover_url
            FROM items i
            WHERE i.status = 'listo'
            ORDER BY i.created_at
            """
        )
        return cur.fetchall()


@contextmanager
def pipeline_run(conn: psycopg.Connection, job_name: str) -> Iterator[dict[str, Any]]:
    """Registra una ejecucion en pipeline_runs: inicio, fin y resultado.

    Uso:
        with pipeline_run(conn, "publish_ml") as run:
            run["publicados"] = 3
    """
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO pipeline_runs (job_name) VALUES (%s) RETURNING id",
            (job_name,),
        )
        run_id = cur.fetchone()["id"]
    conn.commit()

    details: dict[str, Any] = {}
    ok = False
    try:
        yield details
        ok = True
    except Exception as exc:
        details["error"] = repr(exc)
        raise
    finally:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE pipeline_runs
                   SET finished_at = now(), ok = %s, details = %s
                 WHERE id = %s
                """,
                (ok, json.dumps(details, ensure_ascii=False), run_id),
            )
        conn.commit()

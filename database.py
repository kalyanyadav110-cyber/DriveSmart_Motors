"""
database.py
Single Responsibility: own the PostgreSQL connection and provide two
primitives — run_query (SELECT -> DataFrame) and run_action (INSERT/UPDATE/
DELETE -> rowcount). No SQL text lives in this file; that belongs to
queries.py and use_cases.py.
"""
import pandas as pd
import psycopg2

from config import get_db_config

pd.options.future.infer_string = False
pd.options.mode.string_storage = "python"


class DatabaseError(RuntimeError):
    """Raised when a database operation fails."""


def _build_error_message(exc: Exception) -> str:
    if isinstance(exc, psycopg2.Error):
        message = getattr(exc.diag, "message_primary", None) or exc.pgerror or str(exc)
        return f"Database error: {message.strip()}"
    return f"Database error: {exc}"


def get_connection():
    cfg = get_db_config()
    return psycopg2.connect(
        host=cfg.host,
        port=cfg.port,
        dbname=cfg.name,
        user=cfg.user,
        password=cfg.password,
        connect_timeout=5,
    )


def test_connection() -> tuple[bool, str]:
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                version = cur.fetchone()[0]
        return True, version
    except Exception as exc:  # noqa: BLE001
        return False, _build_error_message(exc)


def run_query(sql: str, params: tuple | None = None) -> pd.DataFrame:
    """Execute a SELECT and return the result as a DataFrame."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall() if cur.description else []
                columns = [desc[0] for desc in cur.description] if cur.description else []
            return pd.DataFrame(rows, columns=columns)
    except Exception as exc:  # noqa: BLE001
        raise DatabaseError(_build_error_message(exc)) from exc


def run_action(sql: str, params: tuple | None = None) -> int:
    """Execute an INSERT/UPDATE/DELETE inside a transaction. Returns rowcount."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rowcount = cur.rowcount
            conn.commit()
            return rowcount
    except Exception as exc:  # noqa: BLE001
        raise DatabaseError(_build_error_message(exc)) from exc


def run_transaction(statements: list[tuple[str, tuple]]) -> None:
    """Execute several statements atomically (all succeed or all roll back)."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                for sql, params in statements:
                    cur.execute(sql, params)
            conn.commit()
    except Exception as exc:  # noqa: BLE001
        raise DatabaseError(_build_error_message(exc)) from exc

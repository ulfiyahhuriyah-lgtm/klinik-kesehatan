import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = ROOT / "database" / "schema.sql"


def db_path() -> str:
    # Dibaca setiap pemanggilan agar tes dapat memakai database sementara.
    return os.environ.get("CLINIC_DB", str(ROOT / "backend" / "clinic.db"))


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path(), timeout=10, isolation_level=None,
                           check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    finally:
        conn.close()


@contextmanager
def tx(conn: sqlite3.Connection):
    """Transaksi tulis. BEGIN IMMEDIATE mengunci penulisan lebih awal sehingga
    pengecekan-lalu-tulis tidak bisa disela transaksi lain (anti race condition).
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")

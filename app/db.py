"""Postgres connection pool and schema initialization."""
from contextlib import contextmanager
import os
from pathlib import Path
import queue
import time
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")
load_dotenv(Path(__file__).resolve().parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    uid TEXT PRIMARY KEY,
    diet TEXT NOT NULL,
    city TEXT NOT NULL,
    allergens JSONB NOT NULL DEFAULT '[]'::jsonb,
    budget DOUBLE PRECISION,
    address TEXT NOT NULL DEFAULT '',
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS accounts (
    email TEXT PRIMARY KEY,
    salt BYTEA NOT NULL,
    pw_hash BYTEA NOT NULL,
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tokens (
    token TEXT PRIMARY KEY,
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS carts (
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE,
    dish_id TEXT NOT NULL,
    qty INTEGER NOT NULL,
    PRIMARY KEY (uid, dish_id)
);

CREATE TABLE IF NOT EXISTS previews (
    confirmation_id TEXT PRIMARY KEY,
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE,
    cart JSONB NOT NULL,
    expires DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE,
    placed DOUBLE PRECISION NOT NULL,
    cancelled BOOLEAN NOT NULL DEFAULT FALSE,
    items JSONB NOT NULL,
    total DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id TEXT PRIMARY KEY,
    uid TEXT NOT NULL REFERENCES users(uid) ON DELETE CASCADE,
    state JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

_pool: queue.LifoQueue[tuple[psycopg.Connection, float]] = queue.LifoQueue(maxsize=6)


def _open_conn() -> psycopg.Connection:
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
        keepalives=1,
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=5,
    )


@contextmanager
def get_conn():
    conn = None
    while True:
        try:
            cand, last_used = _pool.get_nowait()
        except queue.Empty:
            break
        if cand.closed:
            continue
        if (time.monotonic() - last_used) > 20.0:
            try:
                cand.execute("SELECT 1")
                cand.commit()
            except psycopg.Error:
                try:
                    cand.close()
                except Exception:
                    pass
                continue
        conn = cand
        break

    if conn is None:
        conn = _open_conn()

    broken = False
    try:
        yield conn
        conn.commit()
    except psycopg.OperationalError:
        broken = True
        try:
            conn.close()
        except Exception:
            pass
        raise
    except Exception:
        try:
            conn.rollback()
        except Exception:
            broken = True
        raise
    finally:
        if not broken and not conn.closed:
            try:
                _pool.put_nowait((conn, time.monotonic()))
            except queue.Full:
                try:
                    conn.close()
                except Exception:
                    pass


def init_db():
    with get_conn() as conn:
        conn.execute(SCHEMA)

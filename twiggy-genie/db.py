"""Postgres connection and schema initialization."""
from contextlib import contextmanager
import os
from pathlib import Path
import threading
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path(__file__).parent.parent / ".env")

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

_local = threading.local()


def _open_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


@contextmanager
def get_conn():
    conn = getattr(_local, "conn", None)
    if conn is None or conn.closed:
        conn = _open_conn()
        _local.conn = conn
    try:
        yield conn
        conn.commit()
    except psycopg.OperationalError:
        _local.conn = None
        try:
            conn.close()
        except Exception:
            pass
        raise
    except Exception:
        try:
            conn.rollback()
        except Exception:
            _local.conn = None
        raise


def init_db():
    with get_conn() as conn:
        conn.execute(SCHEMA)

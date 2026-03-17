"""
db.py — SQLite cache for expensive grid computations.
Persists results across Streamlit sessions so simulations never repeat.
"""
import sqlite3, json
from pathlib import Path

DB_PATH = Path(__file__).parent / "redistricting.db"


def _conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with _conn() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS grid_cache (
            rows      INTEGER NOT NULL,
            cols      INTEGER NOT NULL,
            a_count   INTEGER NOT NULL,
            n_plans   INTEGER NOT NULL,
            n0        INTEGER NOT NULL,
            n1        INTEGER NOT NULL,
            n2        INTEGER NOT NULL,
            computed_at TEXT DEFAULT (datetime('now')),
            PRIMARY KEY (rows, cols, a_count)
        );
        CREATE TABLE IF NOT EXISTS sim_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            rows        INTEGER,
            cols        INTEGER,
            a_count     INTEGER,
            ran_at      TEXT DEFAULT (datetime('now'))
        );
        """)


def get_cached(rows, cols, a_count):
    """Return {0:n, 1:n, 2:n, 'n_plans':n} or None."""
    with _conn() as con:
        row = con.execute(
            "SELECT n0, n1, n2, n_plans FROM grid_cache WHERE rows=? AND cols=? AND a_count=?",
            (rows, cols, a_count)
        ).fetchone()
    if row:
        return {0: row[0], 1: row[1], 2: row[2], "n_plans": row[3]}
    return None


def store_cache(rows, cols, a_count, counts, n_plans):
    with _conn() as con:
        con.execute("""
            INSERT OR REPLACE INTO grid_cache (rows, cols, a_count, n_plans, n0, n1, n2)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (rows, cols, a_count, n_plans, counts[0], counts[1], counts[2]))
        con.execute("INSERT INTO sim_log (rows, cols, a_count) VALUES (?, ?, ?)",
                    (rows, cols, a_count))


def get_all_cached():
    """Return all cached results as a list of dicts (for display)."""
    with _conn() as con:
        rows = con.execute("""
            SELECT rows, cols, a_count, n_plans, n0, n1, n2, computed_at
            FROM grid_cache ORDER BY rows, a_count
        """).fetchall()
    return [{"rows": r[0], "cols": r[1], "a_count": r[2], "n_plans": r[3],
             "seats_0": r[4], "seats_1": r[5], "seats_2": r[6],
             "computed_at": r[7]} for r in rows]


def clear_cache():
    with _conn() as con:
        con.execute("DELETE FROM grid_cache")
        con.execute("DELETE FROM sim_log")


init_db()

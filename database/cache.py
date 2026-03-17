"""
cache.py
========
SQLite database that stores computed grid-simulation results.

Why: counting seat outcomes for a 2x9 grid takes ~60 seconds the first time.
After that, results are read from this file instantly — even after restarting.

Database file: redistricting.db  (created automatically in the project folder)
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "redistricting.db"


def _connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def setup_database():
    """Create tables if they don't exist yet (runs automatically on import)."""
    with _connect() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS grid_results (
                rows        INTEGER NOT NULL,
                cols        INTEGER NOT NULL,
                a_count     INTEGER NOT NULL,
                num_plans   INTEGER NOT NULL,
                wins_0      INTEGER NOT NULL,
                wins_1      INTEGER NOT NULL,
                wins_2      INTEGER NOT NULL,
                saved_at    TEXT DEFAULT (datetime('now')),
                PRIMARY KEY (rows, cols, a_count)
            );

            CREATE TABLE IF NOT EXISTS run_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                rows        INTEGER,
                cols        INTEGER,
                a_count     INTEGER,
                ran_at      TEXT DEFAULT (datetime('now'))
            );
        """)


def load_result(rows, cols, a_count):
    """
    Look up a previously computed result.
    Returns {0: n, 1: n, 2: n, 'num_plans': n}  or  None if not cached.
    """
    with _connect() as con:
        row = con.execute(
            "SELECT wins_0, wins_1, wins_2, num_plans "
            "FROM grid_results WHERE rows=? AND cols=? AND a_count=?",
            (rows, cols, a_count),
        ).fetchone()

    if row:
        return {0: row[0], 1: row[1], 2: row[2], "num_plans": row[3]}
    return None


def save_result(rows, cols, a_count, outcome_counts, num_plans):
    """
    Persist a freshly computed result so it never needs to be recomputed.
    `outcome_counts` is {0: n, 1: n, 2: n}.
    """
    with _connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO grid_results "
            "(rows, cols, a_count, num_plans, wins_0, wins_1, wins_2) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (rows, cols, a_count, num_plans,
             outcome_counts[0], outcome_counts[1], outcome_counts[2]),
        )
        con.execute(
            "INSERT INTO run_history (rows, cols, a_count) VALUES (?, ?, ?)",
            (rows, cols, a_count),
        )


def load_all_results():
    """Return every cached result as a list of dicts (used by the Cache page)."""
    with _connect() as con:
        rows = con.execute(
            "SELECT rows, cols, a_count, num_plans, wins_0, wins_1, wins_2, saved_at "
            "FROM grid_results ORDER BY rows, a_count"
        ).fetchall()
    return [
        {
            "rows": r[0], "cols": r[1], "a_count": r[2], "num_plans": r[3],
            "wins_0": r[4], "wins_1": r[5], "wins_2": r[6], "saved_at": r[7],
        }
        for r in rows
    ]


def clear_all_results():
    """Delete everything from both tables."""
    with _connect() as con:
        con.execute("DELETE FROM grid_results")
        con.execute("DELETE FROM run_history")


# Auto-setup when this module is imported
setup_database()

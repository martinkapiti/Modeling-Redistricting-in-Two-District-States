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

            CREATE TABLE IF NOT EXISTS mcmc_results (
                rows        INTEGER NOT NULL,
                cols        INTEGER NOT NULL,
                a_count     INTEGER NOT NULL,
                n_steps     INTEGER NOT NULL,
                wins_0      INTEGER NOT NULL,
                wins_1      INTEGER NOT NULL,
                wins_2      INTEGER NOT NULL,
                n_samples   INTEGER NOT NULL,
                saved_at    TEXT DEFAULT (datetime('now')),
                PRIMARY KEY (rows, cols, a_count, n_steps)
            );

            CREATE TABLE IF NOT EXISTS clustering_results (
                state           TEXT PRIMARY KEY,
                moran_i         REAL,
                concentration_dem REAL,
                concentration_rep REAL,
                vote_spread     REAL,
                interpretation  TEXT,
                saved_at        TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS data_sources (
                state               TEXT PRIMARY KEY,
                shapefile_path      TEXT,
                downloaded_at       TEXT DEFAULT (datetime('now')),
                vote_source         TEXT DEFAULT 'paper_data.py'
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


# ── MCMC results (large grids) ─────────────────────────────────────────────

def load_mcmc_result(rows, cols, a_count, n_steps):
    """
    Look up a previously computed MCMC result.
    Returns {0: n, 1: n, 2: n, 'n_samples': n}  or  None if not cached.
    """
    with _connect() as con:
        row = con.execute(
            "SELECT wins_0, wins_1, wins_2, n_samples "
            "FROM mcmc_results WHERE rows=? AND cols=? AND a_count=? AND n_steps=?",
            (rows, cols, a_count, n_steps),
        ).fetchone()
    if row:
        return {0: row[0], 1: row[1], 2: row[2], "n_samples": row[3]}
    return None


def save_mcmc_result(rows, cols, a_count, n_steps, outcome_dict):
    """
    Persist a freshly computed MCMC result.
    `outcome_dict` must have keys: wins_0, wins_1, wins_2, n_samples.
    """
    with _connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO mcmc_results "
            "(rows, cols, a_count, n_steps, wins_0, wins_1, wins_2, n_samples) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (rows, cols, a_count, n_steps,
             outcome_dict["wins_0"], outcome_dict["wins_1"],
             outcome_dict["wins_2"], outcome_dict["n_samples"]),
        )


# ── Clustering results ─────────────────────────────────────────────────────

def load_clustering_result(state: str):
    """
    Look up a cached clustering result for a state.
    Returns dict or None.
    """
    with _connect() as con:
        row = con.execute(
            "SELECT state, moran_i, concentration_dem, concentration_rep, "
            "vote_spread, interpretation, saved_at "
            "FROM clustering_results WHERE state=?",
            (state,),
        ).fetchone()
    if row:
        return {
            "state": row[0], "moran_i": row[1],
            "concentration_dem": row[2], "concentration_rep": row[3],
            "vote_spread": row[4], "interpretation": row[5],
            "saved_at": row[6],
        }
    return None


def save_clustering_result(state: str, metrics: dict):
    """
    Persist clustering metrics for a state.
    `metrics` should be the dict returned by core.clustering.compute_district_clustering().
    """
    with _connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO clustering_results "
            "(state, moran_i, concentration_dem, concentration_rep, vote_spread, interpretation) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (state,
             metrics.get("moran_i"), metrics.get("concentration_dem"),
             metrics.get("concentration_rep"), metrics.get("vote_spread"),
             metrics.get("interpretation")),
        )


# ── Data source tracking ───────────────────────────────────────────────────

def log_data_source(state: str, shapefile_path: str):
    """Record that a shapefile has been downloaded for a state."""
    with _connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO data_sources (state, shapefile_path) VALUES (?, ?)",
            (state, str(shapefile_path)),
        )


def get_data_source(state: str):
    """Return the data source record for a state, or None."""
    with _connect() as con:
        row = con.execute(
            "SELECT state, shapefile_path, downloaded_at, vote_source "
            "FROM data_sources WHERE state=?",
            (state,),
        ).fetchone()
    if row:
        return {"state": row[0], "shapefile_path": row[1],
                "downloaded_at": row[2], "vote_source": row[3]}
    return None


# Auto-setup when this module is imported
setup_database()

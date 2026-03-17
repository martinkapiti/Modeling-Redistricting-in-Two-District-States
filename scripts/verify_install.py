"""
verify_install.py
=================
Checks that all required (and optional) packages are installed correctly.

Run this after pip install to confirm everything is working:
    python scripts/verify_install.py
"""

import sys
from pathlib import Path

# Allow importing from project root
sys.path.insert(0, str(Path(__file__).parent.parent))


REQUIRED = [
    ("numpy",      "import numpy; print(numpy.__version__)"),
    ("pandas",     "import pandas; print(pandas.__version__)"),
    ("streamlit",  "import streamlit; print(streamlit.__version__)"),
    ("plotly",     "import plotly; print(plotly.__version__)"),
    ("requests",   "import requests; print(requests.__version__)"),
    ("networkx",   "import networkx; print(networkx.__version__)"),
    ("sklearn",    "import sklearn; print(sklearn.__version__)"),
]

OPTIONAL = [
    ("geopandas",         "import geopandas; print(geopandas.__version__)"),
    ("shapely",           "import shapely; print(shapely.__version__)"),
    ("pyogrio",           "import pyogrio; print(pyogrio.__version__)"),
    ("folium",            "import folium; print(folium.__version__)"),
    ("streamlit_folium",  "import streamlit_folium; print('ok')"),
]


def check_package(name: str, import_stmt: str) -> tuple[bool, str]:
    try:
        ns = {}
        exec(import_stmt, ns)
        version = None
        for val in ns.values():
            if isinstance(val, str):
                version = val
                break
        return True, version or "ok"
    except Exception as e:
        return False, str(e)


def main():
    print("=" * 60)
    print("  Redistricting Dashboard — Dependency Checker")
    print("=" * 60)
    print()

    all_required_ok = True

    print("Required packages:")
    for name, stmt in REQUIRED:
        ok, version = check_package(name, stmt)
        icon = "[PASS]" if ok else "[FAIL]"
        if ok:
            print(f"  {icon}  {name:<22} {version}")
        else:
            print(f"  {icon}  {name:<22} MISSING — run: pip install {name}")
            all_required_ok = False

    print()
    print("Optional packages (for Interactive Map, Real State MCMC, clustering geo view):")
    optional_ok = True
    for name, stmt in OPTIONAL:
        ok, version = check_package(name, stmt)
        icon = "[PASS]" if ok else "[WARN]"
        if ok:
            print(f"  {icon}  {name:<22} {version}")
        else:
            print(f"  {icon}  {name:<22} not installed (optional)")
            optional_ok = False

    print()
    print("=" * 60)
    if all_required_ok:
        print("[OK] All required packages installed. Run: run.bat")
    else:
        print("[!]  Some required packages are missing.")
        print("     Fix with: pip install -r requirements.txt")

    if not optional_ok:
        print()
        print("     Optional geo packages not installed.")
        print("     For maps/geo features:")
        print("       pip install geopandas shapely pyogrio folium streamlit-folium")
        print("     Or (more reliable on Windows):")
        print("       conda install -c conda-forge geopandas")
        print("       pip install folium streamlit-folium")
    print("=" * 60)

    # Also run a quick smoke test of the core modules
    print()
    print("Smoke-testing core modules…")
    try:
        from core.grid import generate_all_plans
        plans = generate_all_plans(3, 2)
        print(f"  [PASS]  core.grid           ({len(plans)} plans for 2×3 grid)")
    except Exception as e:
        print(f"  [FAIL]  core.grid           {e}")

    try:
        from core.metrics import count_seat_outcomes
        c = count_seat_outcomes(3, 2, 3, plans)
        print(f"  [PASS]  core.metrics        ({c})")
    except Exception as e:
        print(f"  [FAIL]  core.metrics        {e}")

    try:
        from core.paper_data import TWO_DISTRICT_STATES_2024
        print(f"  [PASS]  core.paper_data     ({len(TWO_DISTRICT_STATES_2024)} states)")
    except Exception as e:
        print(f"  [FAIL]  core.paper_data     {e}")

    try:
        from core.clustering import clustering_summary_table
        df = clustering_summary_table()
        print(f"  [PASS]  core.clustering     ({len(df)} rows)")
    except Exception as e:
        print(f"  [FAIL]  core.clustering     {e}")

    try:
        from database.cache import setup_database
        setup_database()
        print(f"  [PASS]  database.cache      (redistricting.db ready)")
    except Exception as e:
        print(f"  [FAIL]  database.cache      {e}")

    print()
    print("All checks complete.")


if __name__ == "__main__":
    main()

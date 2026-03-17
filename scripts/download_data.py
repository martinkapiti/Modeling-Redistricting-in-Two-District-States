"""
download_data.py
================
One-time script to pre-download all 7 state shapefiles from the Census Bureau.

Run this before using the Interactive Map or Vote Clustering pages:
    python scripts/download_data.py

Shapefiles are saved to data/shapefiles/<state>/ and only need to be
downloaded once — the app loads them from disk after that.
"""

import sys
from pathlib import Path

# Allow importing from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.real_data import (
    download_shapefile,
    shapefile_cached,
    STATE_FIPS,
)
from core.paper_data import STATE_ORDER
from database.cache import log_data_source


def main():
    print("=" * 60)
    print("  Redistricting Shapefile Downloader")
    print("  Source: US Census Bureau TIGER/Line 2024")
    print("=" * 60)
    print()

    # Check geopandas
    try:
        import geopandas  # noqa: F401
        print("[OK] geopandas is installed.\n")
    except ImportError:
        print("[ERROR] geopandas is not installed.")
        print("  Install with:  pip install geopandas pyogrio")
        print("  Or via conda:  conda install -c conda-forge geopandas")
        sys.exit(1)

    states_to_download = STATE_ORDER
    if len(sys.argv) > 1:
        # Allow downloading specific states: python scripts/download_data.py "Maine" "Idaho"
        states_to_download = [s for s in sys.argv[1:] if s in STATE_ORDER]
        unknown = [s for s in sys.argv[1:] if s not in STATE_ORDER]
        if unknown:
            print(f"[WARNING] Unknown states (will skip): {unknown}")
            print(f"  Valid states: {STATE_ORDER}\n")

    for state in states_to_download:
        if shapefile_cached(state):
            print(f"[SKIP]  {state:<20} already downloaded.")
            continue

        print(f"[DL]    {state:<20} downloading from Census Bureau…", end="", flush=True)
        try:
            folder = download_shapefile(state)
            log_data_source(state, folder)
            print(f" done → {folder}")
        except Exception as e:
            print(f"\n[ERROR] Failed to download {state}: {e}")

    print()
    print("=" * 60)
    print("Done! Shapefiles are saved in data/shapefiles/")
    print("Open the 🗺️ Interactive Map page in the dashboard to view them.")
    print("=" * 60)


if __name__ == "__main__":
    main()

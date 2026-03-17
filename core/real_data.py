"""
real_data.py
============
Downloads and loads real US congressional district shapefiles from the Census Bureau,
then merges them with 2024 vote data from paper_data.py.

Data source: Census TIGER/Line 2024 congressional district shapefiles.
Vote data:   Hardcoded from paper (core/paper_data.py) — no external download needed.

Usage:
    from core.real_data import load_state_geodata, check_geopandas_available
    gdf = load_state_geodata("New Hampshire")   # returns GeoDataFrame
"""

import io
import zipfile
from pathlib import Path

import requests

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER

# ── Census TIGER/Line URL template ────────────────────────────────────────────
# 119th Congress (2024 election)
_TIGER_URL = (
    "https://www2.census.gov/geo/tiger/TIGER2024/CD/"
    "tl_2024_{fips}_cd119.zip"
)

# State FIPS codes for the 7 two-district states
STATE_FIPS = {
    "Hawaii":        "15",
    "Idaho":         "16",
    "Maine":         "23",
    "New Hampshire": "33",
    "Rhode Island":  "44",
    "West Virginia": "54",
    "Montana":       "30",
}

# Approximate centroids for map zoom (lat, lon)
STATE_CENTROIDS = {
    "Hawaii":        (20.5,  -157.5),
    "Idaho":         (44.4,  -114.6),
    "Maine":         (45.4,   -69.2),
    "New Hampshire": (43.7,   -71.5),
    "Rhode Island":  (41.7,   -71.5),
    "West Virginia": (38.5,   -80.6),
    "Montana":       (46.9,  -110.4),
}


def check_geopandas_available() -> bool:
    """Returns True if geopandas (and pyogrio) are importable."""
    try:
        import geopandas  # noqa: F401
        return True
    except ImportError:
        return False


def get_data_dir() -> Path:
    """Returns the data/shapefiles/ directory, creating it if needed."""
    d = Path(__file__).parent.parent / "data" / "shapefiles"
    d.mkdir(parents=True, exist_ok=True)
    return d


def shapefile_cached(state_name: str) -> bool:
    """Returns True if the shapefile for this state has already been downloaded."""
    folder = get_data_dir() / state_name
    return folder.exists() and any(folder.glob("*.shp"))


def download_shapefile(state_name: str) -> Path:
    """
    Downloads the TIGER/Line 2024 congressional district shapefile for a state.
    Extracts into data/shapefiles/<state_name>/. Returns the folder path.
    Raises ValueError for unknown states, requests.RequestException on network error.
    """
    if state_name not in STATE_FIPS:
        raise ValueError(f"Unknown state: {state_name}. Must be one of {list(STATE_FIPS)}")

    fips = STATE_FIPS[state_name].zfill(2)
    url  = _TIGER_URL.format(fips=fips)
    folder = get_data_dir() / state_name
    folder.mkdir(parents=True, exist_ok=True)

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
        zf.extractall(folder)

    return folder


def load_state_geodata(state_name: str):
    """
    Loads the congressional district shapefile for a state and merges with
    2024 vote data from paper_data.py.

    Returns a GeoDataFrame with columns:
        geometry, district_num, district_name, dem, rep, total,
        dem_pct, rep_pct, winner, state

    Raises ImportError if geopandas is not installed.
    Raises FileNotFoundError if the shapefile hasn't been downloaded yet.
    """
    if not check_geopandas_available():
        raise ImportError(
            "geopandas is required to load shapefile data. "
            "Install with: pip install geopandas pyogrio"
        )

    import geopandas as gpd

    folder = get_data_dir() / state_name
    shp_files = list(folder.glob("*.shp"))
    if not shp_files:
        raise FileNotFoundError(
            f"No shapefile found for {state_name}. "
            "Download it first via download_shapefile() or the Interactive Map page."
        )

    gdf = gpd.read_file(shp_files[0])

    # The TIGER file has a CD119FP column = district number (zero-padded string)
    # Normalize to integer for joining
    if "CD119FP" in gdf.columns:
        gdf["district_num"] = gdf["CD119FP"].astype(int)
    elif "GEOID" in gdf.columns:
        # GEOID = SSCCC, last 2 digits = district number
        gdf["district_num"] = gdf["GEOID"].str[-2:].astype(int)
    else:
        # Fallback: assign 1, 2 in order
        gdf["district_num"] = range(1, len(gdf) + 1)

    # Build vote data lookup from paper_data (district index → data row)
    paper_districts = TWO_DISTRICT_STATES_2024[state_name]["districts"]
    vote_lookup = {}
    for i, d in enumerate(paper_districts, start=1):
        vote_lookup[i] = d

    # Merge: sort by district_num so row 0 = district 1, row 1 = district 2
    gdf = gdf.sort_values("district_num").reset_index(drop=True)
    gdf["district_num"] = list(range(1, len(gdf) + 1))  # normalize to 1,2

    for col in ["district_name", "dem", "rep", "total", "dem_pct", "rep_pct", "winner"]:
        gdf[col] = None

    for idx, row in gdf.iterrows():
        dn = row["district_num"]
        if dn in vote_lookup:
            vd = vote_lookup[dn]
            gdf.at[idx, "district_name"] = vd["name"]
            gdf.at[idx, "dem"]           = vd["dem"]
            gdf.at[idx, "rep"]           = vd["rep"]
            gdf.at[idx, "total"]         = vd["total"]
            gdf.at[idx, "dem_pct"]       = vd["dem_pct"]
            gdf.at[idx, "rep_pct"]       = 100.0 - vd["dem_pct"]
            gdf.at[idx, "winner"]        = vd["winner"]

    gdf["state"] = state_name

    # Reproject to WGS84 for Folium (expects lat/lon)
    if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs(epsg=4326)

    return gdf


def get_state_centroid(state_name: str) -> tuple:
    """Returns (lat, lon) for initial map zoom."""
    return STATE_CENTROIDS.get(state_name, (39.5, -98.4))

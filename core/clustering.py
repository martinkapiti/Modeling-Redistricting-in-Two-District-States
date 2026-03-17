"""
clustering.py
=============
Vote clustering analysis for congressional districts.

Measures how geographically concentrated each party's vote is using:
  - Moran's I (spatial autocorrelation)
  - Geographic Concentration Index (Gini-like measure of spatial inequality)
  - Plain-English interpretation of each metric

Does NOT require geopandas for the paper-data-based analysis (the 7 states
only have 2 districts each, so Moran's I uses a simple adjacency matrix).
Richer analysis is available when geopandas is installed (loads actual geometry).
"""

import numpy as np
import pandas as pd

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER


# ══════════════════════════════════════════════════════════════════════════════
#  Moran's I  (manual implementation, no libpysal required)
# ══════════════════════════════════════════════════════════════════════════════

def moran_i(values: np.ndarray, weights: np.ndarray) -> float:
    """
    Compute Moran's I spatial autocorrelation statistic.

    Args:
        values:  1-D array of observed values (e.g., dem_pct per district).
        weights: Square spatial weights matrix (n×n). Row-standardized internally.
                 1 = spatially adjacent, 0 = not adjacent (diagonal = 0).

    Returns:
        Moran's I ∈ [-1, 1]  (+1 = perfectly clustered, 0 = random, -1 = dispersed).
        Returns np.nan if computation is undefined (e.g., zero variance).
    """
    n = len(values)
    if n < 2:
        return np.nan

    # Row-standardize weights
    row_sums = weights.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1   # avoid division by zero
    W = weights / row_sums
    S0 = W.sum()

    if S0 == 0:
        return np.nan

    z = values - values.mean()
    var = (z ** 2).sum()
    if var == 0:
        return np.nan

    spatial_lag = W @ z
    numerator   = n * (z @ spatial_lag)
    denominator = S0 * var

    return float(numerator / denominator)


def _queen_weights(n: int) -> np.ndarray:
    """
    Build a simple adjacency (queen contiguity) matrix for n districts in a line.
    For 2 districts, this is [[0,1],[1,0]].
    """
    W = np.zeros((n, n))
    for i in range(n - 1):
        W[i, i + 1] = 1
        W[i + 1, i] = 1
    return W


# ══════════════════════════════════════════════════════════════════════════════
#  Geographic Concentration Index
# ══════════════════════════════════════════════════════════════════════════════

def geographic_concentration_index(vote_shares: list[float]) -> float:
    """
    Measures how concentrated a party's vote is across districts.

    A simple Gini-like index:  0 = perfectly spread (each district has the same
    share), 1 = perfectly concentrated (one district has all the votes).

    For 2 districts this simplifies to |d1_share - d2_share| / (d1_share + d2_share).

    Args:
        vote_shares: list of vote% values per district (e.g., [71.8, 68.8]).

    Returns:
        Concentration index ∈ [0, 1].
    """
    shares = np.array(vote_shares, dtype=float)
    if shares.sum() == 0:
        return 0.0
    shares /= shares.sum()
    n = len(shares)
    if n == 1:
        return 0.0
    # Gini coefficient
    shares_sorted = np.sort(shares)
    idx = np.arange(1, n + 1)
    gini = (2 * (idx * shares_sorted).sum() - (n + 1) * shares_sorted.sum()) / (n * shares_sorted.sum())
    return float(np.clip(gini, 0, 1))


# ══════════════════════════════════════════════════════════════════════════════
#  Per-state analysis
# ══════════════════════════════════════════════════════════════════════════════

def compute_district_clustering(state_name: str) -> dict:
    """
    Compute clustering metrics for a state using paper data.

    For 2-district states, Moran's I measures whether the two districts have
    similar (high I) or dissimilar (low I) Democratic vote shares relative to
    the state average.

    Returns:
        dict with keys:
            state, n_districts, moran_i,
            concentration_dem, concentration_rep,
            dem_pcts (list), rep_pcts (list),
            vote_spread (max - min dem_pct),
            interpretation (plain English string)
    """
    data = TWO_DISTRICT_STATES_2024[state_name]
    districts = data["districts"]
    n = len(districts)

    dem_pcts = np.array([d["dem_pct"] for d in districts])
    rep_pcts = 100.0 - dem_pcts

    W = _queen_weights(n)
    mi = moran_i(dem_pcts, W)

    conc_dem = geographic_concentration_index(dem_pcts.tolist())
    conc_rep = geographic_concentration_index(rep_pcts.tolist())
    spread   = float(dem_pcts.max() - dem_pcts.min())

    # Plain-English interpretation
    if n == 2:
        if spread < 3:
            interp = (
                f"Both districts are nearly identical in vote share ({dem_pcts[0]:.1f}% vs "
                f"{dem_pcts[1]:.1f}% Dem). The majority party's support is evenly spread "
                "across the state — not concentrated in one area."
            )
        elif spread < 10:
            interp = (
                f"There is a modest difference between districts ({dem_pcts.max():.1f}% vs "
                f"{dem_pcts.min():.1f}% Dem). Some geographic clustering exists but both "
                "districts lean the same direction."
            )
        else:
            interp = (
                f"Large gap between districts ({dem_pcts.max():.1f}% vs {dem_pcts.min():.1f}% Dem). "
                "One district is much more competitive than the other, suggesting strong geographic "
                "sorting of voters."
            )
    else:
        interp = f"Moran's I = {mi:.3f}. " + (
            "Strong spatial clustering of party support."
            if mi > 0.5 else
            "Moderate spatial clustering." if mi > 0 else
            "Dispersed voting patterns (no clustering)."
        )

    return {
        "state":            state_name,
        "n_districts":      n,
        "moran_i":          mi,
        "concentration_dem": conc_dem,
        "concentration_rep": conc_rep,
        "dem_pcts":         dem_pcts.tolist(),
        "rep_pcts":         rep_pcts.tolist(),
        "vote_spread":      spread,
        "interpretation":   interp,
    }


def clustering_summary_table() -> pd.DataFrame:
    """
    Build a summary DataFrame of clustering metrics for all 7 states.

    Returns:
        DataFrame with columns:
            State | Dem% D1 | Dem% D2 | Vote Spread | Moran's I |
            Conc. (Dem) | Conc. (Rep) | Interpretation
    """
    rows = []
    for state in STATE_ORDER:
        m = compute_district_clustering(state)
        data = TWO_DISTRICT_STATES_2024[state]
        outcome = data["outcome"]

        rows.append({
            "State":         state,
            "Dem% D1":       f"{m['dem_pcts'][0]:.1f}%",
            "Dem% D2":       f"{m['dem_pcts'][1]:.1f}%",
            "Vote Spread":   f"{m['vote_spread']:.1f} pp",
            "Moran's I":     f"{m['moran_i']:.3f}" if not np.isnan(m["moran_i"]) else "N/A",
            "Conc. (Dem)":   f"{m['concentration_dem']:.3f}",
            "Conc. (Rep)":   f"{m['concentration_rep']:.3f}",
            "Outcome":       outcome,
            "Interpretation": m["interpretation"],
        })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════════════════
#  Richer clustering with geopandas (optional)
# ══════════════════════════════════════════════════════════════════════════════

def compute_spatial_clustering(gdf) -> dict:
    """
    Compute Moran's I using actual district geometries (area-weighted adjacency).

    Requires geopandas. Falls back to compute_district_clustering() if not available.

    Args:
        gdf: GeoDataFrame from core.real_data.load_state_geodata()

    Returns:
        Same dict as compute_district_clustering(), plus:
            area_weighted_moran_i  (uses district areas as weights)
    """
    try:
        import geopandas as gpd  # noqa: F401
    except ImportError:
        state = gdf["state"].iloc[0] if "state" in gdf.columns else "Unknown"
        return compute_district_clustering(state)

    dem_pcts = gdf["dem_pct"].values.astype(float)
    areas    = gdf.geometry.area.values
    n = len(dem_pcts)

    # Build adjacency: touching districts get weight = shared border length
    W = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            geom_i = gdf.geometry.iloc[i]
            geom_j = gdf.geometry.iloc[j]
            if geom_i is not None and geom_j is not None:
                intersection = geom_i.intersection(geom_j)
                if not intersection.is_empty:
                    W[i, j] = intersection.length if hasattr(intersection, "length") else 1.0

    mi_geo = moran_i(dem_pcts, W)
    state  = gdf["state"].iloc[0] if "state" in gdf.columns else "Unknown"
    result = compute_district_clustering(state)
    result["area_weighted_moran_i"] = mi_geo
    return result

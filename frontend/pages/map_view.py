"""
map_view.py
===========
Interactive map page showing real US congressional district boundaries,
colored by 2024 vote share.

Requires geopandas + folium + streamlit-folium.
If those aren't installed, a friendly install message is shown instead of crashing.
"""

import streamlit as st
import pandas as pd

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from core.real_data import (
    check_geopandas_available,
    shapefile_cached,
    download_shapefile,
    load_state_geodata,
    get_state_centroid,
)
from database.cache import log_data_source, get_data_source
from frontend.styles import DEMOCRAT_BLUE, REPUBLICAN_RED


def _install_instructions():
    st.error("**geopandas** is required for the Interactive Map page.")
    st.markdown("""
    **To install on Windows:**

    **Option 1 — pip (Python 3.11+, usually works):**
    ```
    pip install geopandas pyogrio folium streamlit-folium
    ```

    **Option 2 — conda (most reliable on Windows):**
    ```
    conda install -c conda-forge geopandas
    pip install folium streamlit-folium
    ```

    After installing, restart the app (`run.bat`).
    """)


def _build_folium_map(gdf, state_name: str):
    """Build a Folium map with districts colored by party vote share."""
    import folium

    lat, lon = get_state_centroid(state_name)
    m = folium.Map(location=[lat, lon], zoom_start=7, tiles="CartoDB positron")

    for _, row in gdf.iterrows():
        dem_pct = float(row.get("dem_pct", 50) or 50)
        winner  = str(row.get("winner", "?"))
        dname   = str(row.get("district_name", "District"))
        dem_raw = int(row.get("dem", 0) or 0)
        rep_raw = int(row.get("rep", 0) or 0)

        # Color: blue gradient for Dem wins, red gradient for Rep wins
        if winner == "D":
            intensity = min(1.0, (dem_pct - 50) / 30)   # 50% → light, 80%+ → dark
            r = int(33  + (1 - intensity) * 150)
            g = int(102 + (1 - intensity) * 80)
            b = int(172 + (1 - intensity) * 50)
            fill_color = f"#{r:02x}{g:02x}{b:02x}"
        else:
            intensity = min(1.0, (50 - dem_pct) / 30)   # 50% → light, 20%− → dark
            r = int(214 + (1 - intensity) * 30)
            g = int(96  + (1 - intensity) * 80)
            b = int(77  + (1 - intensity) * 50)
            fill_color = f"#{r:02x}{g:02x}{b:02x}"

        popup_html = f"""
        <b>{dname}</b><br>
        Democratic: {dem_pct:.1f}%<br>
        Republican: {100-dem_pct:.1f}%<br>
        Winner: {'🔵 Democrat' if winner == 'D' else '🔴 Republican'}<br>
        Total votes: {dem_raw + rep_raw:,}
        """

        try:
            geom_json = row.geometry.__geo_interface__
            folium.GeoJson(
                geom_json,
                style_function=lambda _, fc=fill_color: {
                    "fillColor": fc,
                    "color": "white",
                    "weight": 2,
                    "fillOpacity": 0.75,
                },
                popup=folium.Popup(popup_html, max_width=250),
                tooltip=f"{dname}: {dem_pct:.1f}% Dem",
            ).add_to(m)
        except Exception:
            pass   # Skip districts with geometry issues

    return m


def render():
    st.title("🗺️ Interactive District Map")
    st.caption("Real 2024 US congressional district boundaries, colored by vote share.")

    st.markdown("""
    <div class='explainer'>
    This page shows the <b>actual geographic boundaries</b> of congressional districts
    in each two-district state, colored by 2024 vote share.
    District shapefiles are downloaded from the <b>US Census Bureau TIGER/Line</b> database
    (one-time download, ~2 MB per state).
    </div>
    """, unsafe_allow_html=True)

    # ── Dependency check ──────────────────────────────────────────────────────
    if not check_geopandas_available():
        _install_instructions()
        return

    try:
        from streamlit_folium import st_folium
    except ImportError:
        st.error("**streamlit-folium** is not installed.")
        st.code("pip install streamlit-folium folium", language="bash")
        return

    # ── State selector ────────────────────────────────────────────────────────
    state = st.selectbox("Select a state", STATE_ORDER)
    data  = TWO_DISTRICT_STATES_2024[state]
    sw    = data["statewide"]

    # Info cards
    c1, c2, c3 = st.columns(3)
    c1.metric("Statewide Dem%", f"{sw['dem_pct']:.1f}%")
    c2.metric("Statewide Rep%", f"{sw['rep_pct']:.1f}%")
    c3.metric("Outcome", data["outcome"])

    st.divider()

    # ── Shapefile download ────────────────────────────────────────────────────
    cached = shapefile_cached(state)
    if not cached:
        st.info(
            f"District shapefile for **{state}** hasn't been downloaded yet. "
            "Click below for a one-time download (~2 MB from the US Census Bureau)."
        )
        if st.button(f"⬇️ Download {state} shapefile", type="primary"):
            with st.spinner("Downloading from Census Bureau…"):
                try:
                    folder = download_shapefile(state)
                    log_data_source(state, folder)
                    st.success(f"Downloaded! Shapefile saved to `data/shapefiles/{state}/`")
                    st.rerun()
                except Exception as e:
                    st.error(f"Download failed: {e}")
                    st.info(
                        "Try running `python scripts/download_data.py` in your terminal, "
                        "or check your internet connection."
                    )
        return

    # ── Load geodata and render map ───────────────────────────────────────────
    with st.spinner("Loading district map…"):
        try:
            gdf = load_state_geodata(state)
        except Exception as e:
            st.error(f"Could not load shapefile: {e}")
            return

    col_map, col_table = st.columns([2, 1])

    with col_map:
        st.subheader(f"{state} — District Map")
        m = _build_folium_map(gdf, state)
        st_folium(m, width=700, height=480, returned_objects=[])

    with col_table:
        st.subheader("District Results")
        display_cols = ["district_name", "dem_pct", "rep_pct", "winner"]
        available    = [c for c in display_cols if c in gdf.columns]
        df_show = gdf[available].copy()
        df_show = df_show.rename(columns={
            "district_name": "District",
            "dem_pct":       "Dem%",
            "rep_pct":       "Rep%",
            "winner":        "Winner",
        })
        if "Dem%" in df_show.columns:
            df_show["Dem%"] = df_show["Dem%"].apply(lambda x: f"{x:.1f}%" if x else "N/A")
        if "Rep%" in df_show.columns:
            df_show["Rep%"] = df_show["Rep%"].apply(lambda x: f"{x:.1f}%" if x else "N/A")
        if "Winner" in df_show.columns:
            df_show["Winner"] = df_show["Winner"].map({"D": "🔵 Dem", "R": "🔴 Rep"}).fillna("?")

        st.dataframe(df_show, use_container_width=True, hide_index=True)

        # Efficiency Gap reminder
        eg_val  = data["eg"]["efficiency_gap"]
        eg_favors = data["eg"]["favors"]
        st.metric("Efficiency Gap", f"{eg_val:.4f}", help="From paper Table 2")
        if eg_val > 0.08:
            st.warning(f"EG = {eg_val:.1%} (>{8}% threshold) — favors {eg_favors}")
        else:
            st.success(f"EG = {eg_val:.1%} — within the ±8% fairness threshold")

    st.divider()

    # ── Download GeoJSON ──────────────────────────────────────────────────────
    with st.expander("📥 Download district data"):
        col_a, col_b = st.columns(2)
        with col_a:
            geojson_str = gdf[["district_name", "dem_pct", "rep_pct", "winner", "geometry"]]\
                .to_json()
            st.download_button(
                "Download GeoJSON",
                data=geojson_str,
                file_name=f"{state.replace(' ', '_')}_districts.geojson",
                mime="application/json",
            )
        with col_b:
            csv_cols = [c for c in ["district_name", "dem_pct", "rep_pct", "winner"] if c in gdf.columns]
            st.download_button(
                "Download CSV",
                data=gdf[csv_cols].to_csv(index=False),
                file_name=f"{state.replace(' ', '_')}_districts.csv",
                mime="text/csv",
            )

    # ── Data source note ──────────────────────────────────────────────────────
    source = get_data_source(state)
    if source:
        st.caption(f"Shapefile downloaded: {source['downloaded_at']} | Vote data: {source['vote_source']}")
    st.caption("Shapefile source: US Census Bureau TIGER/Line 2024 (119th Congress)")

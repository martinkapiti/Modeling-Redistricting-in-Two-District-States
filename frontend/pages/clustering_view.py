"""
clustering_view.py
==================
Vote Clustering Analysis page.

Shows how geographically concentrated each party's vote is across the 7 two-district states.
Uses Moran's I, Geographic Concentration Index, and per-state vote-spread analysis.

Works without geopandas (uses hardcoded paper data).
With geopandas + downloaded shapefiles, adds geometry-based spatial clustering.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from core.clustering import (
    clustering_summary_table,
    compute_district_clustering,
)
from database.cache import load_clustering_result, save_clustering_result
from frontend.styles import DEMOCRAT_BLUE, REPUBLICAN_RED, NEUTRAL_GRAY


def _vote_spread_chart(summary_df: pd.DataFrame) -> go.Figure:
    """Bar chart showing vote spread (max-min dem%) per state."""
    states = summary_df["State"].tolist()
    spreads_raw = []
    for state in states:
        m = compute_district_clustering(state)
        spreads_raw.append(m["vote_spread"])

    colors = [DEMOCRAT_BLUE if TWO_DISTRICT_STATES_2024[s]["dem_seats"] == 2
              else REPUBLICAN_RED for s in states]

    fig = go.Figure(go.Bar(
        x=states,
        y=spreads_raw,
        marker_color=colors,
        text=[f"{v:.1f} pp" for v in spreads_raw],
        textposition="outside",
    ))
    fig.update_layout(
        title="Vote Spread Between Districts (max Dem% − min Dem%)",
        yaxis_title="Percentage points",
        height=360,
        margin=dict(t=60, b=60),
        showlegend=False,
    )
    fig.add_hline(y=5, line_dash="dash", line_color="gray",
                  annotation_text="5 pp (modest split)", annotation_position="right")
    return fig


def _district_dot_chart() -> go.Figure:
    """Dot chart: each state has 2 dots for its 2 districts' dem_pct."""
    fig = go.Figure()
    statewide_pcts = []
    d1_pcts, d2_pcts, state_labels = [], [], []

    for state in STATE_ORDER:
        data = TWO_DISTRICT_STATES_2024[state]
        dems = [d["dem_pct"] for d in data["districts"]]
        sw   = data["statewide"]["dem_pct"]
        statewide_pcts.append(sw)
        d1_pcts.append(dems[0])
        d2_pcts.append(dems[1])
        state_labels.append(state)

    fig.add_trace(go.Scatter(
        x=state_labels, y=d1_pcts,
        mode="markers", name="District 1",
        marker=dict(size=14, color=DEMOCRAT_BLUE, symbol="circle"),
    ))
    fig.add_trace(go.Scatter(
        x=state_labels, y=d2_pcts,
        mode="markers", name="District 2",
        marker=dict(size=14, color=DEMOCRAT_BLUE, symbol="diamond", opacity=0.6),
    ))
    fig.add_trace(go.Scatter(
        x=state_labels, y=statewide_pcts,
        mode="markers+lines", name="Statewide Dem%",
        marker=dict(size=8, color=NEUTRAL_GRAY),
        line=dict(color=NEUTRAL_GRAY, dash="dot"),
    ))
    fig.add_hline(y=50, line_dash="dash", line_color="red",
                  annotation_text="50% (majority)", annotation_position="right")
    fig.update_layout(
        title="District-level vs. Statewide Democratic Vote Share",
        yaxis_title="Democratic vote % (2024)",
        height=420,
        margin=dict(t=60, b=60),
    )
    return fig


def render():
    st.title("📍 Vote Clustering Analysis")
    st.caption("How geographically concentrated is each party's vote across the 7 two-district states?")

    st.markdown("""
    <div class='explainer'>
    <b>Vote clustering</b> asks: are a party's supporters packed into a few districts, or
    spread evenly across the state? Heavy clustering can produce large Efficiency Gaps even
    without intentional gerrymandering — it's a natural feature of where people live.<br><br>
    This page uses <b>Moran's I</b> (spatial autocorrelation) and a <b>Geographic Concentration
    Index</b> to quantify clustering for each state.
    </div>
    """, unsafe_allow_html=True)

    # ── Summary table ─────────────────────────────────────────────────────────
    st.subheader("Clustering Summary — All 7 States")
    df = clustering_summary_table()

    # Color-code the Vote Spread column
    display_df = df.drop(columns=["Interpretation"])
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(_vote_spread_chart(df), use_container_width=True)
    with chart_col2:
        st.plotly_chart(_district_dot_chart(), use_container_width=True)

    st.divider()

    # ── Explainers ────────────────────────────────────────────────────────────
    with st.expander("📖 What is Moran's I?"):
        st.write("""
        **Moran's I** measures spatial autocorrelation — whether similar values cluster together
        geographically.

        | Value | Meaning |
        |-------|---------|
        | +1.0  | Perfect positive clustering (similar districts next to each other) |
        | 0.0   | Random spatial pattern (no clustering) |
        | -1.0  | Perfect dispersion (dissimilar districts always adjacent) |

        For 2-district states, Moran's I essentially measures whether both districts have
        similar Democratic vote shares. A high Moran's I means both districts lean the same
        way; a low or negative I means they're politically very different from each other.

        **Note:** With only 2 districts, Moran's I has limited statistical power. It's most
        useful for multi-district states (Maryland with 8 districts, Texas with 38, etc.).
        """)

    with st.expander("📖 What is the Geographic Concentration Index?"):
        st.write("""
        The **Concentration Index** (Gini-based) measures how unevenly distributed a party's
        vote is across districts:

        - **0.0** = perfectly even (each district has the same vote share)
        - **1.0** = perfectly concentrated (one district has all the votes)

        In our 2-district case, it simplifies to measuring how different the two districts
        are from each other. States with large inter-district vote spreads (like Hawaii's
        3-point gap vs. Montana's 12-point gap) have higher concentration indices.

        High concentration is not inherently unfair — it often reflects genuine geographic
        sorting of voters (urban vs. rural, coastal vs. inland, etc.).
        """)

    with st.expander("📖 Why does clustering matter for gerrymandering analysis?"):
        st.write("""
        The paper's key question: do the 2-0 sweeps in these 7 states indicate **gerrymandering**,
        or just reflect the natural distribution of voters?

        Vote clustering is central to this answer:
        - **High clustering** (votes packed into one district) inflates the Efficiency Gap naturally,
          even with a perfectly fair map. Accusing a state of gerrymandering based solely on EG
          when voters are geographically clustered would be misleading.
        - **Low clustering** (votes spread evenly) means a large EG is harder to explain without
          map manipulation.

        All 7 states also pass the Partisan Symmetry test (Table 3), which is a stronger signal
        that these sweeps reflect voter geography, not deliberate gerrymandering.
        """)

    st.divider()

    # ── Per-state drill-down ──────────────────────────────────────────────────
    st.subheader("State Drill-Down")
    state = st.selectbox("Select a state for detailed analysis", STATE_ORDER)
    data  = TWO_DISTRICT_STATES_2024[state]
    m     = compute_district_clustering(state)

    col1, col2, col3 = st.columns(3)
    col1.metric("Vote Spread",    f"{m['vote_spread']:.1f} pp",
                help="Max district Dem% minus min district Dem%")
    col2.metric("Conc. (Dem)",    f"{m['concentration_dem']:.3f}",
                help="How concentrated Democratic votes are (0=even, 1=all in one district)")
    col3.metric("Conc. (Rep)",    f"{m['concentration_rep']:.3f}",
                help="How concentrated Republican votes are")

    st.markdown(f"**Interpretation:** {m['interpretation']}")

    # District comparison bar
    districts = data["districts"]
    fig_dist = go.Figure()
    fig_dist.add_trace(go.Bar(
        name="Democratic %",
        x=[d["name"] for d in districts],
        y=[d["dem_pct"] for d in districts],
        marker_color=DEMOCRAT_BLUE,
        text=[f"{d['dem_pct']:.1f}%" for d in districts],
        textposition="inside",
    ))
    fig_dist.add_trace(go.Bar(
        name="Republican %",
        x=[d["name"] for d in districts],
        y=[100 - d["dem_pct"] for d in districts],
        marker_color=REPUBLICAN_RED,
        text=[f"{100-d['dem_pct']:.1f}%" for d in districts],
        textposition="inside",
    ))
    sw_dem = data["statewide"]["dem_pct"]
    fig_dist.add_hline(y=sw_dem, line_dash="dot", line_color="black",
                       annotation_text=f"Statewide Dem avg ({sw_dem:.1f}%)")
    fig_dist.add_hline(y=50, line_dash="dash", line_color="gray",
                       annotation_text="50% majority line")
    fig_dist.update_layout(
        barmode="stack",
        title=f"{state} — District Vote Share Breakdown",
        yaxis_title="Vote %",
        height=380,
        margin=dict(t=60),
    )
    st.plotly_chart(fig_dist, use_container_width=True)

    # Geo map (if available)
    try:
        from core.real_data import check_geopandas_available, shapefile_cached, load_state_geodata
        from streamlit_folium import st_folium
        import folium

        if check_geopandas_available() and shapefile_cached(state):
            st.subheader("Geographic View")
            gdf = load_state_geodata(state)
            from core.real_data import get_state_centroid
            lat, lon = get_state_centroid(state)
            m_map = folium.Map(location=[lat, lon], zoom_start=7, tiles="CartoDB positron")

            for _, row in gdf.iterrows():
                dp = float(row.get("dem_pct", 50) or 50)
                winner = str(row.get("winner", "?"))
                color = DEMOCRAT_BLUE if winner == "D" else REPUBLICAN_RED
                if row.geometry is not None:
                    folium.GeoJson(
                        row.geometry.__geo_interface__,
                        style_function=lambda _, c=color: {
                            "fillColor": c, "color": "white",
                            "weight": 2, "fillOpacity": 0.65,
                        },
                        tooltip=f"{row.get('district_name', '?')}: {dp:.1f}% Dem",
                    ).add_to(m_map)

            st_folium(m_map, width=700, height=380, returned_objects=[])
        elif check_geopandas_available():
            st.caption(
                f"Shapefile for {state} not downloaded yet. "
                "Go to **🗺️ Interactive Map** to download it."
            )
    except Exception:
        pass  # Silently skip geo view if anything fails

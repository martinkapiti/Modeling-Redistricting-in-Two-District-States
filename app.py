"""
app.py
======
Entry point for the Streamlit web app.

To launch:
    streamlit run app.py
Or double-click:
    run.bat

This file only handles page config, the sidebar, and routing.
All real logic lives in the frontend/pages/ folder.
"""

import streamlit as st
from frontend.styles import GLOBAL_CSS
from frontend.pages import home, state_analysis, grid_simulator, cache_viewer
from frontend.pages import map_view, mcmc_analysis, clustering_view

# ─── Page configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Redistricting in Two-District States",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ─── Sidebar navigation ───────────────────────────────────────────────────────
with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/"
        "Gerry-mander_edit.png/220px-Gerry-mander_edit.png",
        caption="The original 'Gerry-mander', Boston Gazette 1812",
        width=170,
    )
    st.markdown("## Navigation")
    page = st.radio(
        label="",
        options=[
            "🏠  Home",
            "📊  2024 State Analysis",
            "🔬  Grid Simulator",
            "🗺️  Interactive Map",
            "🎲  MCMC Ensemble",
            "📍  Vote Clustering",
            "🗄️  Computation Cache",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("**Paper:** Modeling Redistricting in Two-District States")
    st.caption("**Author:** Martin Kapiti · September 2025")
    st.caption("**Advisor:** Dr. Fastenberg")
    st.divider()
    st.caption("Grid results are cached in `redistricting.db`.")

# ─── Route to the selected page ───────────────────────────────────────────────
if   "Home"             in page: home.render()
elif "State Analysis"   in page: state_analysis.render()
elif "Grid Simulator"   in page: grid_simulator.render()
elif "Interactive Map"  in page: map_view.render()
elif "MCMC Ensemble"    in page: mcmc_analysis.render()
elif "Vote Clustering"  in page: clustering_view.render()
elif "Cache"            in page: cache_viewer.render()

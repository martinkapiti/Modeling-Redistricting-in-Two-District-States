"""
cache_viewer.py
===============
Shows every grid simulation that has been computed and stored in the database.
Lets users clear or export the cache.
"""

import streamlit as st
import pandas as pd

from database.cache import load_all_results, clear_all_results
from frontend.charts import chart_cache_heatmap


def render():
    st.title("🗄️ Computation Cache")
    st.markdown("""
    <div class='explainer'>
    All grid simulation results are stored in <code>redistricting.db</code> (SQLite).
    Once a simulation has run, its results are retrieved instantly — no recomputation needed,
    even after restarting the app.
    </div>
    """, unsafe_allow_html=True)

    raw = load_all_results()

    if not raw:
        st.info("No results cached yet. Run simulations in the Grid Simulator page.")
        return

    # Build display DataFrame
    df = pd.DataFrame(raw)
    df["Total Outcomes"] = df["wins_0"] + df["wins_1"] + df["wins_2"]
    df["Vote Share %"]   = (df["a_count"] / (df["rows"] * df["cols"]) * 100).round(1)
    df["P(sweep) %"]     = (df["wins_2"] / df["Total Outcomes"] * 100).round(1)
    df["P(split) %"]     = (df["wins_1"] / df["Total Outcomes"] * 100).round(1)

    st.metric("Cached simulations", len(df))
    st.dataframe(
        df[["rows", "cols", "a_count", "Vote Share %", "num_plans",
            "Total Outcomes", "P(sweep) %", "P(split) %", "saved_at"]]
          .rename(columns={
              "rows": "Rows", "cols": "Cols", "a_count": "a_count",
              "num_plans": "Plans", "saved_at": "Computed at",
          }),
        use_container_width=True,
        hide_index=True,
    )

    # Heatmap
    if len(df) > 1:
        st.subheader("P(2-0 Sweep) across all cached results")
        df_heat = df.rename(columns={"Vote Share %": "vote_share_pct",
                                     "P(sweep) %":  "p_sweep_pct"})
        try:
            st.plotly_chart(chart_cache_heatmap(df_heat), use_container_width=True)
        except Exception:
            st.caption("Not enough data variety to draw heatmap yet.")

    st.divider()

    left, right = st.columns(2)

    with left:
        with st.expander("📥 Export cache to CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download cache CSV",
                data=csv,
                file_name="redistricting_cache.csv",
                mime="text/csv",
            )

    with right:
        with st.expander("⚠️ Clear cache"):
            st.warning("This deletes all stored results. Simulations will need to be rerun.")
            if st.button("🗑️ Clear all cached results", type="secondary"):
                clear_all_results()
                st.success("Cache cleared.")
                st.rerun()

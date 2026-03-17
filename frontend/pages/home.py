"""
home.py
=======
Landing page: paper overview, key concepts, live state list.
"""

import streamlit as st
from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from frontend.styles import DEMOCRAT_BLUE, REPUBLICAN_RED


def render():
    st.title("🗳️ Modeling Redistricting in Two-District States")
    st.markdown(
        "*A Mathematical Exploration of Grid Models and Partisan Symmetry*  \n"
        "Martin Kapiti · September 2025 · Advisor: Dr. Fastenberg"
    )

    left, right = st.columns([2, 1])

    with left:
        st.markdown("""
        <div class='explainer'>
        <b>What this app does:</b> This dashboard is the computational companion to the paper.
        It reproduces every table and figure from the paper as interactive charts, then lets
        you run your own grid simulations — all in one browser window with no switching between
        a terminal and graph windows.
        </div>
        """, unsafe_allow_html=True)

        st.subheader("Background")
        st.write("""
        **Gerrymandering** is when the party in power redraws election district lines to tilt
        results in its favor. The term dates to 1812, when Massachusetts Governor Elbridge Gerry
        signed a map so contorted one district looked like a salamander.

        In 2019, the Supreme Court ruled in *Rucho v. Common Cause* that federal courts cannot
        fix partisan gerrymandering — pushing reformers toward mathematical tools.  This paper
        applies three such tools to the seven U.S. states that had exactly **two congressional
        districts** in 2024, making the math easy to visualize and verify.
        """)

        st.subheader("The three tools used in this paper")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("""
            <div class='metric-card'>
            <b>📐 Efficiency Gap</b><br><br>
            Counts "wasted" votes — those that didn't change who won a seat.
            A fair map wastes equal votes for both parties.
            <br><br>Flagged as problematic: |EG| > 8%.
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown("""
            <div class='metric-card'>
            <b>⚖️ Partisan Symmetry</b><br><br>
            A map is fair if swapping the parties' vote totals also swaps
            which party wins each seat.  Tests whether the map is equally
            generous to both sides.
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown("""
            <div class='metric-card'>
            <b>🔲 Grid Model</b><br><br>
            Places voters on a simple rectangular grid and tests every
            possible connected district plan.  Compares what the math
            expects to what actually happened in 2024.
            </div>
            """, unsafe_allow_html=True)

    with right:
        st.subheader("2024 Two-District States")
        for name in STATE_ORDER:
            s   = TWO_DISTRICT_STATES_2024[name]
            sw  = s["statewide"]
            icon = "🔵" if s["dem_seats"] == 2 else "🔴"
            st.markdown(
                f"{icon} **{name}**  \n"
                f"D: {sw['dem_pct']:.1f}% / R: {sw['rep_pct']:.1f}%  →  **{s['outcome']}**"
            )

        st.divider()
        st.info("Every state produced a **clean sweep** — all seats to one party.  "
                "New Hampshire (53%–47%) is the most surprising case.")
        st.caption("Use the sidebar to explore each section.")

    st.markdown("<div class='footer'>← Use the sidebar to navigate</div>",
                unsafe_allow_html=True)

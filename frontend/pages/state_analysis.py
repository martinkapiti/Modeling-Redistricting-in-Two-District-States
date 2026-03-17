"""
state_analysis.py
=================
2024 State Analysis page: Tables 1, 2, 3 and Figures A, B, C, D.
All data comes from core/paper_data.py — nothing is recomputed here.
"""

import streamlit as st
import pandas as pd

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from database.cache import load_result, save_result
from frontend.charts import (
    chart_vote_vs_seats,
    chart_efficiency_gap,
    chart_nh_symmetry,
    chart_seats_votes_curve,
)


# ─── Build DataFrames from paper data ────────────────────────────────────────

@st.cache_data
def _table1():
    rows = []
    for name in STATE_ORDER:
        s, sw = TWO_DISTRICT_STATES_2024[name], TWO_DISTRICT_STATES_2024[name]["statewide"]
        note = " ★" if name == "New Hampshire" else ""
        rows.append({
            "State":     name + note,
            "Dem Votes": sw["dem"],
            "Rep Votes": sw["rep"],
            "Total":     sw["total"],
            "Dem %":     sw["dem_pct"],
            "Rep %":     sw["rep_pct"],
            "Dem Seats": s["dem_seats"],
            "Rep Seats": 2 - s["dem_seats"],
            "Outcome":   s["outcome"],
        })
    return pd.DataFrame(rows)


@st.cache_data
def _table2():
    rows = []
    for name in STATE_ORDER:
        e = TWO_DISTRICT_STATES_2024[name]["eg"]
        rows.append({
            "State":        name,
            "D1 Wasted D":  e["d1_wasted_dem"],
            "D1 Wasted R":  e["d1_wasted_rep"],
            "D2 Wasted D":  e["d2_wasted_dem"],
            "D2 Wasted R":  e["d2_wasted_rep"],
            "Total WD":     e["total_wasted_dem"],
            "Total WR":     e["total_wasted_rep"],
            "EG":           e["efficiency_gap"],
            "Favors":       e["favors"],
        })
    return pd.DataFrame(rows)


@st.cache_data
def _table3():
    rows = []
    for name in STATE_ORDER:
        sy = TWO_DISTRICT_STATES_2024[name]["symmetry"]
        rows.append({
            "State":          name,
            "Dist D%":        sy["dist_dem_pcts"],
            "Statewide D%":   sy["statewide_dem_pct"],
            "Mirror Target":  sy["mirror_target"],
            "Swing (Δ)":      sy["delta"],
            "After Mirror":   sy["dists_after_mirror"],
            "Actual Seats":   sy["actual_seats"],
            "Mirror Seats":   sy["mirror_seats"],
            "Symmetric?":     "Yes ✅" if sy["is_symmetric"] else "No ❌",
        })
    return pd.DataFrame(rows)


# ─── Styling helpers ─────────────────────────────────────────────────────────

def _style_outcome(val):
    if "2D" in str(val): return "color: #2166ac; font-weight:bold"
    if "2R" in str(val): return "color: #d6604d; font-weight:bold"
    return ""

def _style_dem_pct(val):
    if isinstance(val, float):
        if val > 60: return "background-color: #d0e6f7"
        if val < 40: return "background-color: #fcd9d0"
    return ""

def _style_eg(val):
    if isinstance(val, float):
        if val > 0.20: return "background-color: #ffe0b2; font-weight:bold"
        if val > 0.08: return "background-color: #fff9c4"
    return ""

def _style_symmetric(val):
    if "Yes" in str(val): return "color: green; font-weight:bold"
    if "No"  in str(val): return "color: red;   font-weight:bold"
    return ""


# ─── Page renderer ───────────────────────────────────────────────────────────

def render():
    st.title("📊 2024 State Analysis")
    st.caption("Reproduces Tables 1, 2, and 3 from the paper with interactive charts.")

    # ── Table 1 ──────────────────────────────────────────────────────────────
    st.header("Table 1 — 2024 Election Results")
    st.markdown("""
    <div class='explainer'>
    In 2024, <b>every</b> two-district state produced a clean sweep — one party won both seats.
    The key question: is that the natural result of lopsided vote margins, or could district
    lines have forced the result?  New Hampshire (★) is the most competitive at 53–47 and
    deserves the closest scrutiny.
    </div>
    """, unsafe_allow_html=True)

    df1 = _table1()
    st.dataframe(
        df1.style
           .applymap(_style_outcome, subset=["Outcome"])
           .applymap(_style_dem_pct, subset=["Dem %"])
           .format({
               "Dem Votes": "{:,}", "Rep Votes": "{:,}", "Total": "{:,}",
               "Dem %": "{:.2f}%", "Rep %": "{:.2f}%",
           }),
        use_container_width=True, hide_index=True,
    )
    st.plotly_chart(chart_vote_vs_seats(), use_container_width=True)

    # ── Table 2 ──────────────────────────────────────────────────────────────
    st.header("Table 2 — Efficiency Gap")
    st.markdown("""
    <div class='explainer'>
    <b>Wasted votes</b> are votes that didn't change who won a seat:<br>
    • <b>Losing party</b> — all their votes are wasted (the candidate lost anyway).<br>
    • <b>Winning party</b> — votes above what was needed to win are wasted
      (calculated as loser_votes ÷ 2).<br><br>
    <b>EG = (Total Wasted by Loser − Total Wasted by Winner) / Statewide Votes</b><br><br>
    The <i>Whitford v. Gill</i> (2016) ruling flagged |EG| > 8% as potentially problematic.
    All seven states exceed 8% — but large vote margins naturally produce high EG values
    even on perfectly fair maps.
    </div>
    """, unsafe_allow_html=True)

    df2 = _table2()
    st.dataframe(
        df2.style
           .applymap(_style_eg, subset=["EG"])
           .format({
               "D1 Wasted D": "{:,}", "D1 Wasted R": "{:,}",
               "D2 Wasted D": "{:,}", "D2 Wasted R": "{:,}",
               "Total WD":    "{:,}", "Total WR":    "{:,}",
               "EG": "{:.4f}",
           }),
        use_container_width=True, hide_index=True,
    )
    st.plotly_chart(chart_efficiency_gap(), use_container_width=True)

    with st.expander("📖 How to read the EG chart"):
        st.write("""
        The dashed line marks the 8% legal threshold from *Whitford v. Gill* (2016).
        Blue bars favour Democrats; red bars favour Republicans.  In every case the
        winning party wastes fewer votes — which is expected when vote margins are large.
        **New Hampshire's EG of 0.2327 at a 53–47 split is far more notable than Hawaii's
        0.1486 at 70–30.**  Context is everything.
        """)

    # ── Table 3 ──────────────────────────────────────────────────────────────
    st.header("Table 3 — Partisan Symmetry")
    st.markdown("""
    <div class='explainer'>
    <b>Partisan symmetry</b> asks: if the vote shares were reversed, would each party
    win the same seats the other currently wins?<br><br>
    <b>Test:</b> Apply the swing (Δ) to each district's Democratic percentage.
    If the new percentages flip every winner, the map is symmetric.
    All seven states pass — meaning no systematic partisan bias was found in how the
    districts were drawn.
    </div>
    """, unsafe_allow_html=True)

    df3 = _table3()
    st.dataframe(
        df3.style.applymap(_style_symmetric, subset=["Symmetric?"]),
        use_container_width=True, hide_index=True,
    )
    st.plotly_chart(chart_nh_symmetry(), use_container_width=True)
    st.markdown("""
    <div class='explainer'>
    <b>Reading the diagram:</b> New Hampshire's actual district results were 54.0% Dem and
    52.9% Dem — Dems win both seats.  The mirrored scenario subtracts 6.94 pp from each
    district, giving 47.1% and 46.0% — Republicans would win both seats.  The map is
    <b>symmetric</b>: it's equally generous to whichever party has the majority.
    </div>
    """, unsafe_allow_html=True)

    # ── Grid Predictions ─────────────────────────────────────────────────────
    st.header("Table 4 — Grid Model Predictions vs. Reality")
    st.markdown("""
    <div class='explainer'>
    For each state we map the majority party's vote share to the nearest equivalent
    in a 2×9 grid (18 cells).  We count across <i>all valid connected plans</i> and
    <i>all vote arrangements</i> how often the majority party wins both seats vs. splits.
    <br><br>
    Results are <b>cached in the local database</b> — the first run takes ~1–2 minutes;
    every future run is instant.
    </div>
    """, unsafe_allow_html=True)

    ROWS, COLS, TOTAL = 9, 2, 18

    if st.button("▶  Compute / Load Grid Predictions", type="primary"):
        from core.grid import generate_all_plans
        from core.metrics import count_seat_outcomes

        @st.cache_resource(show_spinner="Building district plans for 2×9 grid…")
        def _plans():
            return generate_all_plans(ROWS, COLS)

        plans = _plans()
        pred_rows = []
        bar = st.progress(0, text="Loading predictions…")

        for i, name in enumerate(STATE_ORDER):
            s   = TWO_DISTRICT_STATES_2024[name]
            sw  = s["statewide"]
            maj = sw["dem_pct"] if s["dem_seats"] == 2 else sw["rep_pct"]
            ac  = max(TOTAL // 4 + 1, min(round(maj / 100 * TOTAL), TOTAL // 2))

            cached = load_result(ROWS, COLS, ac)
            if cached:
                c = cached
            else:
                with st.spinner(f"Computing {name} (a_count={ac})…"):
                    c = count_seat_outcomes(ROWS, COLS, ac, plans)
                    save_result(ROWS, COLS, ac, c, len(plans))

            tot = c[0] + c[1] + c[2]
            pred_rows.append({
                "State":         name,
                "Real Majority": f"{maj:.2f}%",
                "Grid a/18":     f"{ac}/18",
                "P(2-0 sweep)":  f"{c[2]/tot*100:.1f}%",
                "P(1-1 split)":  f"{c[1]/tot*100:.1f}%",
                "Actual 2024":   "2-0 Sweep",
                "Expected?":     "Yes ✅" if c[2] > c[1] else "Mixed ⚠️",
            })
            bar.progress((i + 1) / len(STATE_ORDER), text=f"Done: {name}")

        st.dataframe(pd.DataFrame(pred_rows), use_container_width=True, hide_index=True)
        st.success("Done. Results stored in local database for instant future access.")

        # Figure B
        st.subheader("Figure B — Grid Model Seats-Votes Curve")
        curve = []
        for ac in range(5, 14):
            c   = load_result(ROWS, COLS, ac)
            if c is None:
                with st.spinner(f"Computing a_count={ac}…"):
                    from core.metrics import count_seat_outcomes
                    c = count_seat_outcomes(ROWS, COLS, ac, plans)
                    save_result(ROWS, COLS, ac, c, len(plans))
            tot = c[0] + c[1] + c[2]
            curve.append((ac / TOTAL, c[2] / tot, c[1] / tot))

        st.plotly_chart(chart_seats_votes_curve(curve), use_container_width=True)
        st.markdown("""
        <div class='explainer'>
        Every state sits at 100% on the y-axis (they all swept).  The orange curve shows
        what the grid model predicts.  States on the right (high majority share) were
        almost mathematically guaranteed to sweep.  New Hampshire, near 53%, sits in the
        model's "mixed zone" where a 1-1 split would not have been unusual.
        </div>
        """, unsafe_allow_html=True)

    else:
        st.info("Click the button above to compute grid predictions.  "
                "First run takes ~1–2 min; all future runs are instant from the database.")

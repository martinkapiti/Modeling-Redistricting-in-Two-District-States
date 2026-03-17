"""
grid_simulator.py
=================
Interactive grid simulator page.
Users pick a grid size and vote split, hit Run, and see results inline.
"""

import streamlit as st
import pandas as pd

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from core.grid import generate_all_plans
from core.metrics import count_seat_outcomes, compute_full_metrics
from core.mcmc import mcmc_grid_outcomes
from database.cache import load_result, save_result, load_mcmc_result, save_mcmc_result
from frontend.charts import (
    chart_grid_outcome_bars,
    chart_grid_eg_distribution,
    chart_grid_seats_votes,
)

_EXHAUSTIVE_MAX_ROWS = 9   # rows above this use MCMC instead of full enumeration


@st.cache_resource(show_spinner="Generating district plans…")
def _get_plans(rows, cols=2):
    return generate_all_plans(rows, cols)


def render():
    st.title("🔬 Interactive Grid Simulator")
    st.caption("Reproduce the paper's grid analysis for any grid size and vote split.")
    st.markdown("""
    <div class='explainer'>
    This simulator enumerates <b>every valid connected 2-district plan</b> for a 2×r grid and
    computes gerrymandering metrics across <b>every possible vote arrangement</b>.
    Results are stored in the local database — once computed, they never need to repeat.
    </div>
    """, unsafe_allow_html=True)

    # ── Controls ─────────────────────────────────────────────────────────────
    ctrl_col, info_col = st.columns([1, 2])

    with ctrl_col:
        st.subheader("⚙️ Controls")
        rows  = st.select_slider(
            "Grid rows (r)",
            options=[3, 5, 7, 9, 11, 13, 15, 17, 19, 21],
            value=9,
        )
        cols  = 2
        total = rows * cols
        use_mcmc = rows > _EXHAUSTIVE_MAX_ROWS

        if use_mcmc:
            st.warning(
                f"⚠️ 2×{rows} grids are too large for exhaustive enumeration. "
                "**MCMC sampling** will be used instead."
            )
            n_steps = st.select_slider(
                "MCMC steps",
                options=[10_000, 25_000, 50_000, 100_000],
                value=50_000,
                help="More steps = more accurate, but slower.",
            )
        else:
            n_steps = None

        a_count = st.slider(
            "Party A vote count (a_count)",
            min_value=max(2, total // 4 + 1),
            max_value=total // 2,
            value=min(10, total // 2),
            help=f"a_count out of {total} total cells = Party A's vote share",
        )
        vote_share = a_count / total

        st.metric("Party A vote share", f"{vote_share:.1%}")
        st.metric("Grid size",          f"2×{rows}  ({total} cells)")

        # Show if this matches a real state
        with st.expander("🗺️ Which real state does this resemble?"):
            matched = False
            for name in STATE_ORDER:
                s   = TWO_DISTRICT_STATES_2024[name]
                sw  = s["statewide"]
                maj = (sw["dem_pct"] if s["dem_seats"] == 2 else sw["rep_pct"]) / 100
                nearest = max(total // 4 + 1, min(round(maj * total), total // 2))
                if nearest == a_count:
                    st.success(f"**{name}** — {maj:.1%} majority maps to a_count={nearest}/{total}")
                    matched = True
            if not matched:
                st.caption(f"a_count={a_count}/{total} ≈ {vote_share:.1%} — no exact state match.")

        run_button = st.button("▶  Run Simulation", type="primary", use_container_width=True)

    with info_col:
        st.subheader("How the grid works")
        st.write(f"""
        A **2×{rows} grid** has **{total} cells**, each representing a voter block.
        The grid is divided into two connected districts of **{total//2} cells each**.

        - **Party A** controls {a_count} of {total} cells — that's **{vote_share:.1%}** of the statewide vote.
        - **Party B** controls {total-a_count} cells — **{1-vote_share:.1%}**.

        The simulator tests **every valid connected district plan** and **every possible spatial
        arrangement** of Party A's {a_count} cells.  It counts how often each seat outcome occurs.

        This mirrors the MCMC ensemble approach used in real redistricting research, but on
        a simplified grid instead of actual precinct maps.
        """)

    st.divider()

    # ── Run / load ────────────────────────────────────────────────────────────
    if run_button:
        if use_mcmc:
            # ── MCMC path (large grids) ────────────────────────────────────
            cached = load_mcmc_result(rows, cols, a_count, n_steps)
            if cached:
                c_raw = cached
                st.info(
                    f"Loaded from cache. ({c_raw['n_samples']:,} sampled evaluations — "
                    "MCMC, not exhaustive enumeration)"
                )
            else:
                with st.spinner(f"Running MCMC ({n_steps:,} steps)… up to 90 seconds."):
                    c_raw = mcmc_grid_outcomes(rows, cols, a_count, n_steps)
                    save_mcmc_result(rows, cols, a_count, n_steps, c_raw)
                st.success(f"Done! {c_raw['n_samples']:,} evaluations saved to cache.")

            c = {0: c_raw["wins_0"], 1: c_raw["wins_1"], 2: c_raw["wins_2"]}
            total_outcomes = c[0] + c[1] + c[2]
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("MCMC Steps",     f"{n_steps:,}")
            k2.metric("Total Samples",  f"{c_raw['n_samples']:,}")
            k3.metric("P(2-0 sweep)",   f"{c[2]/total_outcomes:.1%}")
            k4.metric("P(1-1 split)",   f"{c[1]/total_outcomes:.1%}")

        else:
            # ── Exhaustive path (small grids) ──────────────────────────────
            plans = _get_plans(rows, cols)
            cached = load_result(rows, cols, a_count)
            if cached:
                c = cached
                st.info(f"Loaded from database cache. ({len(plans)} valid plans)")
            else:
                with st.spinner("Computing… this may take up to 60 seconds for large grids."):
                    c = count_seat_outcomes(rows, cols, a_count, plans)
                    save_result(rows, cols, a_count, c, len(plans))
                st.success("Done! Results saved to database — instant next time.")

            total_outcomes = c[0] + c[1] + c[2]
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Valid Plans",    f"{len(plans):,}")
            k2.metric("Total Outcomes", f"{total_outcomes:,}")
            k3.metric("P(2-0 sweep)",   f"{c[2]/total_outcomes:.1%}")
            k4.metric("P(1-1 split)",   f"{c[1]/total_outcomes:.1%}")

        st.plotly_chart(chart_grid_outcome_bars(c, rows, a_count), use_container_width=True)

        # ── Detailed metrics (exhaustive only) ────────────────────────────────
        if not use_mcmc:
            if st.checkbox("Show detailed metrics (EG distribution + seats-votes curve)"):
                cache_key = f"full_df_{rows}_{a_count}"
                if cache_key not in st.session_state:
                    with st.spinner("Building full metrics DataFrame…"):
                        df_full = compute_full_metrics(rows, cols, a_count, plans)
                        st.session_state[cache_key] = df_full
                df_full = st.session_state[cache_key]

                left_chart, right_chart = st.columns(2)
                with left_chart:
                    st.plotly_chart(chart_grid_eg_distribution(df_full), use_container_width=True)
                    pct_over = (df_full["efficiency_gap"].abs() > 0.08).mean()
                    st.caption(f"{pct_over:.1%} of outcomes exceed the |EG| > 8% threshold.")
                with right_chart:
                    st.plotly_chart(chart_grid_seats_votes(df_full), use_container_width=True)

                with st.expander("📥 Download full results as CSV"):
                    csv = df_full.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"grid_2x{rows}_a{a_count}.csv",
                        mime="text/csv",
                    )
        else:
            st.caption(
                "Detailed EG distribution is available for grids ≤ 2×9 (exhaustive mode). "
                "For full MCMC ensemble analysis, use the **🎲 MCMC Ensemble** page."
            )

        # ── Compare multiple vote splits side by side ─────────────────────────
        st.subheader("Compare across vote splits")
        extra_counts = st.multiselect(
            "Add more a_count values to compare side by side:",
            options=list(range(max(2, total // 4 + 1), total // 2 + 1)),
            default=[],
        )
        if extra_counts:
            import plotly.graph_objects as go
            fig_compare = go.Figure()
            for ac in [a_count] + extra_counts:
                if use_mcmc:
                    c2_raw = load_mcmc_result(rows, cols, ac, n_steps)
                    if c2_raw is None:
                        with st.spinner(f"Computing a_count={ac} via MCMC…"):
                            c2_raw = mcmc_grid_outcomes(rows, cols, ac, n_steps)
                            save_mcmc_result(rows, cols, ac, n_steps, c2_raw)
                    c2 = {0: c2_raw["wins_0"], 1: c2_raw["wins_1"], 2: c2_raw["wins_2"]}
                    tot2 = c2[0] + c2[1] + c2[2]
                else:
                    c2 = load_result(rows, cols, ac)
                    if c2 is None:
                        with st.spinner(f"Computing a_count={ac}…"):
                            c2 = count_seat_outcomes(rows, cols, ac, plans)
                            save_result(rows, cols, ac, c2, len(plans))
                    tot2 = c2[0] + c2[1] + c2[2]
                fig_compare.add_trace(go.Bar(
                    name=f"a={ac}/{total} ({ac/total:.0%})",
                    x=["Wins 0 seats", "1-1 Split", "Wins both seats"],
                    y=[c2[0] / tot2 * 100, c2[1] / tot2 * 100, c2[2] / tot2 * 100],
                ))
            fig_compare.update_layout(
                barmode="group",
                title="Outcome Comparison Across Vote Splits",
                yaxis=dict(title="% of outcomes"),
                height=380,
            )
            st.plotly_chart(fig_compare, use_container_width=True)

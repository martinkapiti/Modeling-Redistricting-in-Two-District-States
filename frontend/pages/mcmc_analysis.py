"""
mcmc_analysis.py
================
MCMC Ensemble Analysis page.

Two modes:
  - Large Grid: MCMC sampling for 2×r grids where r > 9 (no geographic data needed).
  - Real State: Illustrative ReCom chain on actual district geometries (requires geopandas).

Large grids are too big to enumerate exhaustively — this page uses Markov Chain Monte Carlo
to sample ~50,000 valid district plans and estimate seat-outcome probabilities.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from core.paper_data import STATE_ORDER
from core.mcmc import mcmc_grid_outcomes, mcmc_convergence_trace
from database.cache import load_mcmc_result, save_mcmc_result
from frontend.charts import chart_grid_outcome_bars
from frontend.styles import DEMOCRAT_BLUE, REPUBLICAN_RED, NEUTRAL_GRAY


_EXHAUSTIVE_MAX_ROWS = 9   # rows above this switch to MCMC


def _outcome_bar_chart(wins: dict, rows: int, a_count: int, n_samples: int, mode: str = "MCMC"):
    """Build an outcome bar chart from MCMC result dict."""
    total = wins[0] + wins[1] + wins[2]
    if total == 0:
        return go.Figure()
    labels = ["Party A wins 0 seats", "1–1 Split", "Party A wins both seats"]
    values = [wins[0] / total * 100, wins[1] / total * 100, wins[2] / total * 100]
    colors = [REPUBLICAN_RED, NEUTRAL_GRAY, DEMOCRAT_BLUE]

    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=colors,
        text=[f"{v:.1f}%" for v in values],
        textposition="outside",
    ))
    fig.update_layout(
        title=f"2×{rows} Grid — {mode} Outcome Distribution (a={a_count}/{rows*2})",
        yaxis=dict(title="% of sampled outcomes", range=[0, 105]),
        height=380,
        margin=dict(t=60, b=40),
    )
    return fig


def _convergence_chart(trace: list[dict]):
    """Build a convergence diagnostic line chart."""
    if not trace:
        return go.Figure()
    df = pd.DataFrame(trace)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["step"], y=df["p_wins_2"] * 100,
        mode="lines", name="P(sweep)",
        line=dict(color=DEMOCRAT_BLUE, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["step"], y=df["p_wins_1"] * 100,
        mode="lines", name="P(1-1 split)",
        line=dict(color=NEUTRAL_GRAY, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["step"], y=df["p_wins_0"] * 100,
        mode="lines", name="P(0 seats)",
        line=dict(color=REPUBLICAN_RED, width=2),
    ))
    fig.update_layout(
        title="Convergence Diagnostic — Running Average of Seat Probabilities",
        xaxis_title="MCMC Step",
        yaxis_title="Running % of outcomes",
        height=350,
        margin=dict(t=60, b=40),
    )
    return fig


def render():
    st.title("🎲 MCMC Ensemble Analysis")
    st.caption("Sample redistricting plans using Markov Chain Monte Carlo.")

    st.markdown("""
    <div class='explainer'>
    For small grids (2×3 through 2×9), we can check <b>every single valid district plan</b> exhaustively.
    But a 2×11 grid has over 2,000 valid plans, and a 2×21 grid has billions — enumeration
    becomes impossible.<br><br>
    <b>MCMC (Markov Chain Monte Carlo)</b> solves this by taking a <i>random walk</i> through
    the space of valid plans, sampling proportionally to their likelihood.  After a burn-in period,
    the sampled plans follow the same distribution as exhaustive enumeration would — without
    having to enumerate them all.
    </div>
    """, unsafe_allow_html=True)

    mode = st.radio(
        "Analysis mode",
        ["🔲  Large Grid (no extra install needed)", "🗺️  Real State Map (requires geopandas)"],
        horizontal=True,
    )

    st.divider()

    # ══════════════════════════════════════════════════════════════════════════
    #  LARGE GRID MODE
    # ══════════════════════════════════════════════════════════════════════════
    if "Large Grid" in mode:
        st.subheader("Large Grid MCMC")

        ctrl_col, info_col = st.columns([1, 2])

        with ctrl_col:
            rows = st.select_slider(
                "Grid rows (r)",
                options=[11, 13, 15, 17, 19, 21],
                value=15,
            )
            cols = 2
            total = rows * cols

            a_count = st.slider(
                "Party A vote count (a_count)",
                min_value=max(2, total // 4 + 1),
                max_value=total // 2,
                value=min(round(total * 0.55), total // 2),
                help=f"a_count out of {total} total cells",
            )
            vote_share = a_count / total
            st.metric("Party A vote share", f"{vote_share:.1%}")

            n_steps = st.select_slider(
                "MCMC steps",
                options=[10_000, 25_000, 50_000, 100_000],
                value=50_000,
                help="More steps = more accurate, but slower. 50k is a good balance.",
            )

            show_convergence = st.checkbox("Show convergence diagnostic")
            run_btn = st.button("▶  Run MCMC", type="primary", use_container_width=True)

        with info_col:
            st.subheader("How MCMC works here")
            st.write(f"""
            A **2×{rows} grid** has **{total} cells** and far too many valid connected district
            plans to enumerate by hand.

            The MCMC chain starts with one valid plan (top half / bottom half), then:
            1. Picks a random **boundary cell** on the border between the two districts.
            2. Proposes **flipping** it to the other district.
            3. **Accepts** the flip if both districts remain connected (equal size guaranteed).
            4. Repeats {n_steps:,} times.

            After a **burn-in period** (first 10% of steps, discarded), each accepted state is a
            random sample from the distribution of all valid plans.

            For each sampled plan, **{200} random vote arrangements** of Party A's {a_count} cells
            are tested to estimate seat-outcome probabilities.
            """)

        if run_btn:
            # Try cache first
            cached = load_mcmc_result(rows, cols, a_count, n_steps)
            if cached:
                wins = cached
                st.info(
                    f"Loaded from cache. ({wins['n_samples']:,} total evaluations — "
                    "instant because this was already computed.)"
                )
            else:
                with st.spinner(f"Running MCMC ({n_steps:,} steps)… this may take 30–90 seconds."):
                    wins = mcmc_grid_outcomes(rows, cols, a_count, n_steps)
                    save_mcmc_result(rows, cols, a_count, n_steps, wins)
                st.success(f"Done! {wins['n_samples']:,} total plan×vote evaluations. Saved to cache.")

            total_outcomes = wins["wins_0"] + wins["wins_1"] + wins["wins_2"]
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("MCMC Steps",     f"{n_steps:,}")
            k2.metric("Total Outcomes", f"{wins['n_samples']:,}")
            k3.metric("P(2-0 sweep)",   f"{wins['wins_2']/total_outcomes:.1%}")
            k4.metric("P(1-1 split)",   f"{wins['wins_1']/total_outcomes:.1%}")

            st.plotly_chart(
                _outcome_bar_chart(
                    {0: wins["wins_0"], 1: wins["wins_1"], 2: wins["wins_2"]},
                    rows, a_count, wins["n_samples"]
                ),
                use_container_width=True,
            )

            if show_convergence:
                with st.spinner("Computing convergence trace…"):
                    trace = mcmc_convergence_trace(
                        rows, cols, a_count,
                        n_steps=min(n_steps, 30_000),
                        checkpoint_every=500,
                    )
                st.plotly_chart(_convergence_chart(trace), use_container_width=True)
                st.caption(
                    "The lines show the running average of each seat outcome as the chain progresses. "
                    "When they flatten, the chain has converged — earlier steps (burn-in) are noisy."
                )

        # ── Compare multiple a_counts ──────────────────────────────────────────
        if run_btn or st.session_state.get(f"mcmc_compare_{rows}"):
            st.subheader("Compare across vote splits")
            extra = st.multiselect(
                "Add more a_count values to compare:",
                options=list(range(max(2, rows*2 // 4 + 1), rows*2 // 2 + 1)),
                default=[],
                key=f"mcmc_extra_{rows}",
            )
            if extra:
                fig_cmp = go.Figure()
                for ac in ([a_count] + extra):
                    c2 = load_mcmc_result(rows, cols, ac, n_steps)
                    if c2 is None:
                        with st.spinner(f"Computing a_count={ac}…"):
                            c2 = mcmc_grid_outcomes(rows, cols, ac, n_steps)
                            save_mcmc_result(rows, cols, ac, n_steps, c2)
                    tot2 = c2["wins_0"] + c2["wins_1"] + c2["wins_2"]
                    fig_cmp.add_trace(go.Bar(
                        name=f"a={ac}/{rows*2} ({ac/(rows*2):.0%})",
                        x=["Wins 0", "1-1 Split", "Wins Both"],
                        y=[c2["wins_0"]/tot2*100, c2["wins_1"]/tot2*100, c2["wins_2"]/tot2*100],
                    ))
                fig_cmp.update_layout(
                    barmode="group",
                    title="MCMC Outcome Comparison Across Vote Splits",
                    yaxis_title="% of outcomes",
                    height=380,
                )
                st.plotly_chart(fig_cmp, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  REAL STATE MODE
    # ══════════════════════════════════════════════════════════════════════════
    else:
        st.subheader("Real State MCMC (Illustrative)")

        try:
            from core.real_data import check_geopandas_available, shapefile_cached, load_state_geodata
            if not check_geopandas_available():
                raise ImportError("geopandas not installed")
        except ImportError:
            st.error("**geopandas** is required for Real State MCMC.")
            st.code("pip install geopandas pyogrio", language="bash")
            st.info(
                "While geopandas installs, try the **Large Grid** mode above — "
                "it runs entirely within Python with no extra dependencies."
            )
            return

        state = st.selectbox("Select a state", STATE_ORDER)

        if not shapefile_cached(state):
            st.warning(
                f"Shapefile for **{state}** not downloaded yet. "
                "Go to the **🗺️ Interactive Map** page to download it first."
            )
            return

        n_steps = st.select_slider(
            "Ensemble steps", options=[100, 250, 500, 1000], value=500
        )

        if st.button("▶  Run Ensemble", type="primary"):
            with st.spinner("Loading district map and running ensemble…"):
                try:
                    gdf = load_state_geodata(state)
                    from core.mcmc import run_recom_ensemble
                    df_ensemble = run_recom_ensemble(gdf, n_steps=n_steps)
                except Exception as e:
                    st.error(f"Ensemble failed: {e}")
                    return

            st.success(f"Ensemble complete — {n_steps} steps recorded.")

            # Seat distribution
            seat_counts = df_ensemble["dem_seats"].value_counts().sort_index()
            fig_seats = go.Figure(go.Bar(
                x=[f"{v} Dem seats" for v in seat_counts.index],
                y=seat_counts.values / seat_counts.sum() * 100,
                marker_color=[REPUBLICAN_RED, NEUTRAL_GRAY, DEMOCRAT_BLUE][:len(seat_counts)],
                text=[f"{v/seat_counts.sum()*100:.1f}%" for v in seat_counts.values],
                textposition="outside",
            ))
            fig_seats.update_layout(
                title=f"{state} — Seat Distribution Across Ensemble",
                yaxis_title="% of steps",
                height=350,
            )
            st.plotly_chart(fig_seats, use_container_width=True)

            # EG distribution
            fig_eg = px.histogram(
                df_ensemble, x="eg", nbins=30,
                title=f"{state} — Efficiency Gap Distribution Across Ensemble",
                labels={"eg": "Efficiency Gap"},
                color_discrete_sequence=[DEMOCRAT_BLUE],
            )
            fig_eg.add_vline(x=0.08, line_dash="dash", line_color="red",
                             annotation_text="+8% threshold")
            fig_eg.add_vline(x=-0.08, line_dash="dash", line_color="red",
                             annotation_text="-8% threshold")
            st.plotly_chart(fig_eg, use_container_width=True)

            st.info(
                "**Note:** For 2-district states, there is essentially only one valid partition "
                "(the existing district boundary), so the ensemble shows the actual vote shares "
                "rather than truly alternative maps. This demonstrates the ReCom technique used "
                "in real multi-district redistricting research."
            )

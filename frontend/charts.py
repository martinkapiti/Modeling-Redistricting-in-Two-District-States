"""
charts.py
=========
Every Plotly chart used in the app, one function per chart.
Functions are pure: they take data in, return a Plotly Figure out.
No Streamlit calls live here — only chart construction.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from core.paper_data import TWO_DISTRICT_STATES_2024, STATE_ORDER
from frontend.styles import DEMOCRAT_BLUE, REPUBLICAN_RED, NEUTRAL_ORANGE, NEUTRAL_GRAY


# ─── Figure A — Vote share vs. Seat share ────────────────────────────────────

def chart_vote_vs_seats():
    dem_vote_pcts  = [TWO_DISTRICT_STATES_2024[s]["statewide"]["dem_pct"] for s in STATE_ORDER]
    dem_seat_pcts  = [TWO_DISTRICT_STATES_2024[s]["dem_seats"] / 2 * 100  for s in STATE_ORDER]

    import pandas as pd
    df = pd.DataFrame({
        "State":  STATE_ORDER * 2,
        "Value":  dem_vote_pcts + dem_seat_pcts,
        "Type":   ["Vote Share"] * 7 + ["Seat Share"] * 7,
    })
    fig = px.bar(
        df, x="State", y="Value", color="Type", barmode="group",
        color_discrete_map={"Vote Share": DEMOCRAT_BLUE, "Seat Share": "#7ab4d4"},
        title="Figure A — Democratic Vote Share vs. Seat Share (2024)",
        text="Value",
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.add_hline(y=50, line_dash="dash", line_color="black",
                  annotation_text="50 %", annotation_position="right")
    fig.update_layout(
        yaxis=dict(title="Share (%)", range=[0, 115]),
        legend_title="",
        height=430,
    )
    return fig


# ─── Figure B — Seats-votes curve + real state dots ──────────────────────────

def chart_seats_votes_curve(curve_data):
    """
    curve_data: list of (majority_vote_share_0_to_1, p_sweep, p_split) tuples
                computed by the grid model.
    """
    xs      = [d[0] * 100 for d in curve_data]
    p_sweep = [d[1] * 100 for d in curve_data]
    p_split = [d[2] * 100 for d in curve_data]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=xs, y=p_sweep, mode="lines+markers",
        line=dict(color=NEUTRAL_ORANGE, width=2.5),
        name="P(2-0 sweep)",
        hovertemplate="%{x:.1f}% vote → %{y:.1f}% chance of sweep",
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=p_split, mode="lines+markers",
        line=dict(color=NEUTRAL_GRAY, width=1.8, dash="dash"),
        name="P(1-1 split)",
        hovertemplate="%{x:.1f}% vote → %{y:.1f}% chance of split",
    ))

    # Overlay one dot per real state
    for name in STATE_ORDER:
        s   = TWO_DISTRICT_STATES_2024[name]
        sw  = s["statewide"]
        maj = sw["dem_pct"] if s["dem_seats"] == 2 else sw["rep_pct"]
        col = DEMOCRAT_BLUE if s["dem_seats"] == 2 else REPUBLICAN_RED
        fig.add_trace(go.Scatter(
            x=[maj], y=[100],
            mode="markers+text",
            marker=dict(color=col, size=11, symbol="diamond"),
            text=[name[:4]],
            textposition="top center",
            textfont=dict(size=9, color=col),
            name=name,
            hovertemplate=f"<b>{name}</b><br>Majority vote: {maj:.2f}%<br>Actual: 2-0 sweep",
        ))

    fig.add_hline(y=50, line_dash="dot", line_color="gray", opacity=0.5)
    fig.update_layout(
        title="Figure B — Grid Model Seats-Votes Curve with Real State Outcomes",
        xaxis=dict(title="Majority-party vote share (%)", range=[40, 80]),
        yaxis=dict(title="Probability (%)", range=[-5, 115]),
        height=480,
        legend=dict(orientation="v", x=1.01),
    )
    return fig


# ─── Figure C — Efficiency gap bars ─────────────────────────────────────────

def chart_efficiency_gap():
    egs    = [TWO_DISTRICT_STATES_2024[s]["eg"]["efficiency_gap"] for s in STATE_ORDER]
    favors = [TWO_DISTRICT_STATES_2024[s]["eg"]["favors"] for s in STATE_ORDER]
    colors = [DEMOCRAT_BLUE if f == "Dem" else REPUBLICAN_RED for f in favors]

    fig = go.Figure(go.Bar(
        x=STATE_ORDER, y=egs,
        marker_color=colors,
        text=[f"{e:.4f}" for e in egs],
        textposition="outside",
    ))
    fig.add_hline(
        y=0.08, line_dash="dot", line_color="black",
        annotation_text="8% threshold (Whitford v. Gill)",
        annotation_position="top right",
    )
    fig.update_layout(
        title="Figure C — Efficiency Gap by State",
        yaxis=dict(title="|EG|", range=[0, 0.30]),
        height=420,
        showlegend=False,
    )
    return fig


# ─── Figure D — New Hampshire partisan symmetry ───────────────────────────────

def chart_nh_symmetry():
    nh  = TWO_DISTRICT_STATES_2024["New Hampshire"]
    sym = nh["symmetry"]
    d1_orig, d2_orig = 54.03, 52.89
    d1_mirror_str, d2_mirror_str = sym["dists_after_mirror"].split(",")
    d1_m = float(d1_mirror_str.strip())
    d2_m = float(d2_mirror_str.strip())

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=[
            "Actual — Dems win 53.47% statewide  →  2D-0R",
            "Mirrored — Reps win 46.53% statewide  →  0D-2R ✅",
        ],
    )
    for col_idx, (p1, p2) in enumerate([(d1_orig, d2_orig), (d1_m, d2_m)], start=1):
        for dist_i, pct in enumerate([p1, p2]):
            winner = "D" if pct > 50 else "R"
            fill   = DEMOCRAT_BLUE if winner == "D" else REPUBLICAN_RED
            label  = (
                f"{'NH-' + str(dist_i + 1)}"
                f"<br>{pct:.1f}% D / {100 - pct:.1f}% R"
                f"<br>{'Dem wins' if winner == 'D' else 'Rep wins'}"
            )
            fig.add_shape(
                type="rect",
                x0=dist_i * 1.3, x1=dist_i * 1.3 + 1.1,
                y0=0, y1=1,
                fillcolor=fill, opacity=0.75, line_width=0,
                row=1, col=col_idx,
            )
            fig.add_annotation(
                x=dist_i * 1.3 + 0.55, y=0.5,
                text=label,
                font=dict(color="white", size=12),
                showarrow=False,
                row=1, col=col_idx,
            )

    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(
        title="Figure D — New Hampshire Partisan Symmetry",
        height=290,
        plot_bgcolor="white",
        margin=dict(t=90, b=20),
    )
    return fig


# ─── Grid simulator charts ────────────────────────────────────────────────────

def chart_grid_outcome_bars(outcome_counts, rows, a_count):
    """Bar chart showing P(A wins 0 / 1 / 2 seats) for a specific grid run."""
    total  = outcome_counts[0] + outcome_counts[1] + outcome_counts[2]
    labels = ["Majority wins 0 seats", "1-1 Split", "Majority wins both seats"]
    pcts   = [outcome_counts[k] / total * 100 for k in [0, 1, 2]]
    colors = [REPUBLICAN_RED, NEUTRAL_GRAY, DEMOCRAT_BLUE]

    fig = go.Figure(go.Bar(
        x=labels, y=pcts,
        marker_color=colors,
        text=[f"{p:.1f}%" for p in pcts],
        textposition="outside",
    ))
    total_cells = rows * 2
    fig.update_layout(
        title=(
            f"Seat Outcome Distribution — 2×{rows} grid  |  "
            f"a_count = {a_count}/{total_cells} ({a_count/total_cells:.1%})"
        ),
        yaxis=dict(title="% of all outcomes", range=[0, 115]),
        height=380,
        showlegend=False,
    )
    return fig


def chart_grid_eg_distribution(df):
    """Histogram of efficiency gap values across all (arrangement, plan) pairs."""
    fig = px.histogram(
        df, x="efficiency_gap", nbins=40,
        color_discrete_sequence=[DEMOCRAT_BLUE],
        title="Efficiency Gap Distribution",
        labels={"efficiency_gap": "Efficiency Gap"},
    )
    fig.add_vline(x=0,     line_dash="solid", line_color="black",       annotation_text="EG = 0")
    fig.add_vline(x=0.08,  line_dash="dot",   line_color=REPUBLICAN_RED, annotation_text="+8%")
    fig.add_vline(x=-0.08, line_dash="dot",   line_color=REPUBLICAN_RED, annotation_text="−8%")
    fig.update_layout(height=320)
    return fig


def chart_grid_seats_votes(df):
    """Seats-votes curve built from the full metrics DataFrame."""
    g = df.groupby("vote_share_a")["seat_share_a"].agg(["mean", "std"]).reset_index()

    fig = go.Figure()
    # Shaded ±1 SD band
    fig.add_trace(go.Scatter(
        x=g["vote_share_a"] * 100,
        y=(g["mean"] + g["std"].fillna(0)).clip(0, 1) * 100,
        mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=g["vote_share_a"] * 100,
        y=(g["mean"] - g["std"].fillna(0)).clip(0, 1) * 100,
        fill="tonexty", fillcolor="rgba(33,102,172,0.15)",
        mode="lines", line=dict(width=0), name="±1 SD band", hoverinfo="skip",
    ))
    # Mean line
    fig.add_trace(go.Scatter(
        x=g["vote_share_a"] * 100, y=g["mean"] * 100,
        mode="lines+markers",
        line=dict(color=DEMOCRAT_BLUE, width=2.5),
        name="Mean seat share (A)",
    ))
    # Proportionality diagonal
    fig.add_trace(go.Scatter(
        x=[0, 100], y=[0, 100],
        mode="lines", line=dict(color="black", dash="dash", width=1),
        name="Proportionality",
    ))
    fig.update_layout(
        title="Seats-Votes Curve",
        xaxis=dict(title="Party A vote share (%)"),
        yaxis=dict(title="Party A seat share (%)", range=[-5, 105]),
        height=320,
    )
    return fig


def chart_cache_heatmap(df_cache):
    """Heatmap of P(2-0 sweep) across all cached grid sizes and vote shares."""
    import pandas as pd
    pivot = df_cache.pivot_table(
        index="vote_share_pct", columns="rows",
        values="p_sweep_pct", aggfunc="mean",
    )
    fig = px.imshow(
        pivot,
        color_continuous_scale="RdBu_r",
        labels=dict(x="Grid rows (r)", y="Majority vote share (%)", color="P(sweep) %"),
        title="P(2-0 Sweep) — All Cached Results",
        aspect="auto",
    )
    return fig

# -*- coding: utf-8 -*-
"""
Gerrymandering.py
=================
Companion code to "Modeling Redistricting in Two-District States"
by Martin Kapiti (September 2025).

Mode 1 — Analyze 2024 Two-District States
  Reproduces Tables 1, 2, 3 from the paper (exact vote totals, efficiency gap,
  partisan symmetry) and compares real outcomes to the grid model.

Mode 2 — Interactive Grid Simulator
  Enumerate all valid connected 2-district plans for a 2xr grid, compute
  gerrymandering metrics across all possible vote arrangements.
"""

from itertools import combinations
import math, textwrap

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted")
DEM_C  = "#2166ac"
REP_C  = "#d6604d"
GRAY   = "#999999"
ORANGE = "#f5a623"   # paper bar-chart colour

# ═══════════════════════════════════════════════════════════════════════════
# 1.  PAPER DATA  (Tables 1, 2, 3 — exact values from the paper)
# ═══════════════════════════════════════════════════════════════════════════

TWO_DISTRICT_STATES_2024 = {
    "Hawaii": {
        "sw":  {"dem": 329802, "rep": 139508, "total": 469310,
                "dem_pct": 70.27, "rep_pct": 29.73},
        "dem_seats": 2, "outcome": "2D-0R",
        "d": [{"name":"HI-1","dem":163921,"rep":64226,"total":228147,"dem_pct":71.85,"winner":"D"},
              {"name":"HI-2","dem":165881,"rep":75282,"total":241163,"dem_pct":68.78,"winner":"D"}],
        "eg": {"d1wa":32113,"d1wb":64226,"d2wa":37641,"d2wb":75282,
               "wa":69754,"wb":139508,"eg":0.1486,"favors":"Dem"},
        "sym": {"dist_d_pcts":"71.8, 66.5","sw_d_pct":69.03,"mirror":30.97,
                "delta":-38.06,"after_mirror":"33.7, 28.4",
                "seats":"2D-0R","seats_m":"0D-2R","ok":True},
    },
    "Idaho": {
        "sw":  {"dem": 244885, "rep": 581267, "total": 826152,
                "dem_pct": 29.64, "rep_pct": 70.36},
        "dem_seats": 0, "outcome": "0D-2R",
        "d": [{"name":"ID-1","dem":118656,"rep":331150,"total":449806,"dem_pct":26.38,"winner":"R"},
              {"name":"ID-2","dem":126229,"rep":250117,"total":376346,"dem_pct":33.54,"winner":"R"}],
        "eg": {"d1wa":118656,"d1wb":59328,"d2wa":126229,"d2wb":63114,
               "wa":244885,"wb":122442,"eg":0.1482,"favors":"Rep"},
        "sym": {"dist_d_pcts":"25.4, 31.0","sw_d_pct":28.03,"mirror":71.97,
                "delta":+43.94,"after_mirror":"69.3, 74.9",
                "seats":"0D-2R","seats_m":"2D-0R","ok":True},
    },
    "Maine": {
        "sw":  {"dem": 445995, "rep": 348872, "total": 794867,
                "dem_pct": 56.11, "rep_pct": 43.89},
        "dem_seats": 2, "outcome": "2D-0R",
        "d": [{"name":"ME-1","dem":249798,"rep":154849,"total":404647,"dem_pct":61.73,"winner":"D"},
              {"name":"ME-2","dem":196197,"rep":194023,"total":390220,"dem_pct":50.28,"winner":"D"}],
        "eg": {"d1wa":77424,"d1wb":154849,"d2wa":97011,"d2wb":194023,
               "wa":174435,"wb":348872,"eg":0.2195,"favors":"Dem"},
        "sym": {"dist_d_pcts":"58.7, 50.3","sw_d_pct":54.70,"mirror":45.30,
                "delta":-9.40,"after_mirror":"49.3, 40.9",
                "seats":"2D-0R","seats_m":"0D-2R","ok":True},
    },
    "New Hampshire": {
        "sw":  {"dem": 803485, "rep": 373882, "total": 1177367,
                "dem_pct": 53.47, "rep_pct": 46.53},
        "dem_seats": 2, "outcome": "2D-0R",
        "d": [{"name":"NH-1","dem":218564,"rep":185926,"total":404490,"dem_pct":54.03,"winner":"D"},
              {"name":"NH-2","dem":211039,"rep":187956,"total":398995,"dem_pct":52.89,"winner":"D"}],
        "eg": {"d1wa":92963,"d1wb":185926,"d2wa":93978,"d2wb":187956,
               "wa":186941,"wb":373882,"eg":0.2327,"favors":"Dem"},
        "sym": {"dist_d_pcts":"54.0, 52.9","sw_d_pct":53.47,"mirror":46.53,
                "delta":-6.94,"after_mirror":"47.1, 46.0",
                "seats":"2D-0R","seats_m":"0D-2R","ok":True},
    },
    "Rhode Island": {
        "sw":  {"dem": 289980, "rep": 179232, "total": 469212,
                "dem_pct": 61.80, "rep_pct": 38.20},
        "dem_seats": 2, "outcome": "2D-0R",
        "d": [{"name":"RI-1","dem":137796,"rep":70335,"total":208131,"dem_pct":66.21,"winner":"D"},
              {"name":"RI-2","dem":152184,"rep":108897,"total":261081,"dem_pct":58.29,"winner":"D"}],
        "eg": {"d1wa":35167,"d1wb":70335,"d2wa":54448,"d2wb":108897,
               "wa":89615,"wb":179232,"eg":0.191,"favors":"Dem"},
        "sym": {"dist_d_pcts":"63.0, 58.2","sw_d_pct":60.42,"mirror":39.58,
                "delta":-20.84,"after_mirror":"42.2, 37.4",
                "seats":"2D-0R","seats_m":"0D-2R","ok":True},
    },
    "West Virginia": {
        "sw":  {"dem": 200813, "rep": 496681, "total": 697494,
                "dem_pct": 28.79, "rep_pct": 71.21},
        "dem_seats": 0, "outcome": "0D-2R",
        "d": [{"name":"WV-1","dem":90038,"rep":228491,"total":318529,"dem_pct":28.27,"winner":"R"},
              {"name":"WV-2","dem":110775,"rep":268190,"total":378965,"dem_pct":29.23,"winner":"R"}],
        "eg": {"d1wa":90038,"d1wb":45019,"d2wa":110775,"d2wb":55387,
               "wa":200813,"wb":100406,"eg":0.144,"favors":"Rep"},
        "sym": {"dist_d_pcts":"24.2, 29.2","sw_d_pct":27.76,"mirror":72.24,
                "delta":+44.48,"after_mirror":"68.7, 73.7",
                "seats":"0D-2R","seats_m":"2D-0R","ok":True},
    },
    "Montana": {
        "sw":  {"dem": 237373, "rep": 350217, "total": 587590,
                "dem_pct": 40.40, "rep_pct": 59.60},
        "dem_seats": 0, "outcome": "0D-2R",
        "d": [{"name":"MT-1","dem":143824,"rep":168669,"total":312493,"dem_pct":46.02,"winner":"R"},
              {"name":"MT-2","dem":93549,"rep":181548,"total":275097,"dem_pct":34.00,"winner":"R"}],
        "eg": {"d1wa":143824,"d1wb":71912,"d2wa":93549,"d2wb":46774,
               "wa":237373,"wb":118686,"eg":0.202,"favors":"Rep"},
        "sym": {"dist_d_pcts":"44.6, 33.9","sw_d_pct":39.73,"mirror":60.27,
                "delta":+20.54,"after_mirror":"65.1, 54.4",
                "seats":"0D-2R","seats_m":"2D-0R","ok":True},
    },
}

STATE_ORDER = ["Hawaii","Idaho","Maine","New Hampshire",
               "Rhode Island","West Virginia","Montana"]

# ═══════════════════════════════════════════════════════════════════════════
# 2.  GRID UTILITIES
# ═══════════════════════════════════════════════════════════════════════════

def get_neighbors(cell, rows, cols):
    r, c = cell
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr, nc = r+dr, c+dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield (nr, nc)


def is_connected(cells, rows, cols):
    cells = set(cells)
    if not cells: return False
    start = next(iter(cells))
    visited, stack = {start}, [start]
    while stack:
        cur = stack.pop()
        for nbr in get_neighbors(cur, rows, cols):
            if nbr in cells and nbr not in visited:
                visited.add(nbr); stack.append(nbr)
    return visited == cells


def generate_all_plans(rows, cols=2):
    """Return all valid (connected, equal-population) 2-district plans."""
    total = rows * cols
    all_cells = [(r,c) for r in range(rows) for c in range(cols)]
    half = total // 2
    plans, seen = [], set()
    for combo in combinations(all_cells, half):
        d1 = frozenset(combo)
        if d1 in seen: continue
        d2 = frozenset(all_cells) - d1
        if is_connected(d1, rows, cols) and is_connected(d2, rows, cols):
            plans.append((d1, d2))
            seen.add(d1); seen.add(d2)
    return plans


def ascii_plan(rows, cols, d1):
    grid = [['.' for _ in range(cols)] for _ in range(rows)]
    for r, c in d1: grid[r][c] = '#'
    return '\n'.join(' '.join(row) for row in grid)

# ═══════════════════════════════════════════════════════════════════════════
# 3.  GRID METRICS
# ═══════════════════════════════════════════════════════════════════════════

def wasted_votes(party_votes, district_size):
    threshold = district_size // 2 + 1
    return party_votes - threshold if party_votes >= threshold else party_votes


def efficiency_gap_for_outcome(d1_a, d2_a, district_size):
    d1_b, d2_b = district_size-d1_a, district_size-d2_a
    wa = wasted_votes(d1_a, district_size) + wasted_votes(d2_a, district_size)
    wb = wasted_votes(d1_b, district_size) + wasted_votes(d2_b, district_size)
    return (wa - wb) / (district_size * 2)


def count_seat_outcomes(rows, cols, a_count, plans):
    """Fast version: return {0:n, 1:n, 2:n} without building full DataFrame."""
    total = rows * cols
    dist_size = total // 2
    maj = dist_size // 2 + 1
    cell_list = [(r,c) for r in range(rows) for c in range(cols)]
    c2i = {cell: i for i, cell in enumerate(cell_list)}
    pidx = [([c2i[c] for c in d1], [c2i[c] for c in d2]) for d1, d2 in plans]
    counts = {0:0, 1:0, 2:0}
    for a_cells in combinations(range(total), a_count):
        a_set = set(a_cells)
        for d1i, d2i in pidx:
            d1a = sum(1 for i in d1i if i in a_set)
            d2a = sum(1 for i in d2i if i in a_set)
            seats = int(d1a >= maj) + int(d2a >= maj)
            counts[seats] += 1
    return counts


def compute_full_metrics(rows, cols, a_count, plans):
    """Full DataFrame (one row per arrangement x plan). Used in Mode 2."""
    total = rows * cols
    dist_size = total // 2
    maj = dist_size // 2 + 1
    cell_list = [(r,c) for r in range(rows) for c in range(cols)]
    c2i = {cell: i for i, cell in enumerate(cell_list)}
    pidx = [([c2i[c] for c in d1], [c2i[c] for c in d2]) for d1, d2 in plans]
    vote_share_a = a_count / total
    records = []
    for a_cells in combinations(range(total), a_count):
        a_set = set(a_cells)
        for pid, (d1i, d2i) in enumerate(pidx):
            d1a = sum(1 for i in d1i if i in a_set)
            d2a = sum(1 for i in d2i if i in a_set)
            seats = int(d1a >= maj) + int(d2a >= maj)
            eg = efficiency_gap_for_outcome(d1a, d2a, dist_size)
            vs1, vs2 = d1a/dist_size, d2a/dist_size
            records.append({
                "plan_id": pid,
                "vote_share_a": round(vote_share_a, 4),
                "seats_a": seats,
                "seat_share_a": seats / 2,
                "efficiency_gap": round(eg, 4),
                "mean_median_diff": round((vs1+vs2)/2 - vote_share_a, 4),
            })
    return pd.DataFrame(records)


def partisan_bias(df):
    mid = df[np.abs(df["vote_share_a"] - 0.5) < 0.02]
    return np.nan if mid.empty else mid["seat_share_a"].mean() - 0.5

# ═══════════════════════════════════════════════════════════════════════════
# 4.  TABLE PRINTING  (Mode 1)
# ═══════════════════════════════════════════════════════════════════════════

def section(title, width=74):
    print("\n" + "═"*width)
    print(f"  {title}")
    print("═"*width)


def print_table_1():
    section("TABLE 1 — 2024 U.S. House Election Results in Two-District States")
    hdr = f"{'State':<16} {'Dem Votes':>11} {'Rep Votes':>11} {'Total':>11} {'Dem%':>7} {'Rep%':>7} {'D Seats':>8} {'R Seats':>8} {'Outcome':>9}"
    print(f"\n  {hdr}")
    print("  " + "-"*82)
    for name in STATE_ORDER:
        s = TWO_DISTRICT_STATES_2024[name]
        sw = s["sw"]
        note = " *" if name == "New Hampshire" else "  "
        print(f"  {name:<16} {sw['dem']:>11,} {sw['rep']:>11,} {sw['total']:>11,}"
              f" {sw['dem_pct']:>7.2f} {sw['rep_pct']:>7.2f}"
              f" {s['dem_seats']:>8} {2-s['dem_seats']:>8}  {s['outcome']}{note}")
    print(textwrap.dedent("""
  * New Hampshire is the most competitive state (53–47 split). A 1–1 seat
    split was plausible there — yet Democrats still won both seats in 2024.
    This paper investigates whether that outcome signals gerrymandering.

  Reading this table: Every single two-district state produced a "sweep" —
  all seats going to one party. The key question is whether large vote margins
  naturally produce sweeps, or whether the district lines forced the outcome.
    """).rstrip())


def print_table_2():
    section("TABLE 2 — Efficiency Gap Breakdown (Paper Table 2)")
    print(textwrap.dedent("""
  Wasted votes = votes that did not affect who won a seat:
    • Losing party: ALL their votes are wasted.
    • Winning party: votes ABOVE the threshold needed to win (loser_votes / 2).
  EG = (Total Wasted by Loser − Total Wasted by Winner) / Statewide Total
    """).rstrip())
    hdr = (f"  {'State':<16} {'D1-WA':>9} {'D1-WB':>9} {'D2-WA':>9} {'D2-WB':>9}"
           f" {'Tot WA':>9} {'Tot WB':>9} {'EG':>7} {'Favors'}")
    print(f"\n{hdr}")
    print("  " + "-"*85)
    for name in STATE_ORDER:
        e = TWO_DISTRICT_STATES_2024[name]["eg"]
        print(f"  {name:<16} {e['d1wa']:>9,} {e['d1wb']:>9,} {e['d2wa']:>9,} {e['d2wb']:>9,}"
              f" {e['wa']:>9,} {e['wb']:>9,} {e['eg']:>7.4f}  {e['favors']}")
    print(textwrap.dedent("""
  Interpretation
  --------------
  An |EG| above 8% is the judicial threshold flagged in Whitford v. Gill (2016).
  All seven states exceed 8% — but this does NOT automatically mean gerrymandering.
  When one party wins 60–70% of votes, large EG values are mathematically expected
  even on a perfectly fair map. Context matters: New Hampshire's EG of 0.23 at a
  53–47 statewide split is more noteworthy than Hawaii's 0.15 at a 70–30 split.
    """).rstrip())


def print_table_3():
    section("TABLE 3 — Partisan Symmetry Analysis (Paper Table 3)")
    print(textwrap.dedent("""
  A map is SYMMETRIC if the seat outcome mirrors when vote shares are swapped.
  Example: if Dems win both seats at 60%, Republicans should also win both
  seats if THEY ever reach 60%. We test this by applying the same swing to
  each district's vote share and checking the new outcome.
    """).rstrip())
    hdr = (f"  {'State':<16} {'Dist D%':>12} {'SW D%':>7} {'Mirror':>7}"
           f" {'Δ':>7} {'After Mirror':>14} {'Seats':>7} {'@ Mirror':>9} {'OK?':>5}")
    print(f"\n{hdr}")
    print("  " + "-"*88)
    for name in STATE_ORDER:
        sy = TWO_DISTRICT_STATES_2024[name]["sym"]
        ok = "Yes ✓" if sy["ok"] else "No  ✗"
        print(f"  {name:<16} {sy['dist_d_pcts']:>12} {sy['sw_d_pct']:>7.2f}"
              f" {sy['mirror']:>7.2f} {sy['delta']:>+7.2f}"
              f" {sy['after_mirror']:>14} {sy['seats']:>7} {sy['seats_m']:>9} {ok:>5}")
    print(textwrap.dedent("""
  All seven states PASS the partisan symmetry test.
  The map treats both parties equally: if the vote shares were reversed,
  the losing party would win both seats with the same margin it currently loses.
  This means none of these states shows evidence of structural partisan bias
  in the way districts were drawn.
    """).rstrip())


def print_grid_predictions(plans_9=None):
    """
    For each state, map their real vote share to the nearest a_count in a
    2x9 grid (18 cells), then show what the model predicts vs what happened.
    """
    section("TABLE 4 — Grid Model Predictions vs. Reality  (2×9 grid, 18 cells)")
    print(textwrap.dedent("""
  The grid model treats a state as an 18-cell rectangular grid split into two
  districts of 9 cells each. All possible vote arrangements are tested across
  all valid connected plans. For each state, we find the nearest equivalent
  a_count (majority party cells) and report the fraction of (arrangement, plan)
  pairs that produce a 2-0 sweep vs a 1-1 split.
    """).rstrip())

    if plans_9 is None:
        print("\n  Computing all valid district plans for 2×9 grid ...", end=" ", flush=True)
        plans_9 = generate_all_plans(rows=9, cols=2)
        print(f"found {len(plans_9)} plans.")

    rows, cols = 9, 2
    total = rows * cols   # 18
    cache = {}

    print(f"\n  {'State':<16} {'Real Maj%':>10} {'Grid a/18':>10}"
          f" {'P(2-0 sweep)':>14} {'P(1-1 split)':>14} {'Actual':>8} {'Match?':>7}")
    print("  " + "-"*82)

    for name in STATE_ORDER:
        s = TWO_DISTRICT_STATES_2024[name]
        sw = s["sw"]
        # majority party
        if s["dem_seats"] == 2:
            maj_pct = sw["dem_pct"] / 100
        else:
            maj_pct = sw["rep_pct"] / 100
        a_count = round(maj_pct * total)
        a_count = max(total//4 + 1, min(a_count, total//2))  # clamp to [25%, 50%]

        if a_count not in cache:
            print(f"  [computing a_count={a_count}...]", end="\r", flush=True)
            cache[a_count] = count_seat_outcomes(rows, cols, a_count, plans_9)

        c = cache[a_count]
        total_obs = sum(c.values())
        p_sweep = c[2] / total_obs
        p_split = c[1] / total_obs
        actual = "2-0 sweep"
        match  = "Yes ✓" if p_sweep > 0.5 else "Possible"
        print(f"  {name:<16} {maj_pct*100:>9.2f}% {a_count:>4}/{total}"
              f" {p_sweep*100:>13.1f}% {p_split*100:>13.1f}%"
              f" {actual:>9} {match:>7}")

    print(textwrap.dedent("""
  Interpretation
  --------------
  States with a majority vote share above ~60% show overwhelmingly high P(2-0 sweep),
  meaning the grid model EXPECTS a sweep — the real outcome is no surprise.
  New Hampshire (53%) and Maine (56%) sit near the model's "mixed zone" where both
  2-0 sweeps and 1-1 splits are plausible. New Hampshire winning both seats for Dems
  is consistent with model expectations but not guaranteed — this is where closer
  scrutiny of the district lines is most warranted.
    """).rstrip())
    return plans_9

# ═══════════════════════════════════════════════════════════════════════════
# 5.  MODE 1 VISUALIZATIONS
# ═══════════════════════════════════════════════════════════════════════════

def plot_figure_a():
    """Figure A — Vote share vs. Seat share for all 7 states."""
    states = STATE_ORDER
    dem_pcts    = [TWO_DISTRICT_STATES_2024[s]["sw"]["dem_pct"] / 100 for s in states]
    seat_shares = [TWO_DISTRICT_STATES_2024[s]["dem_seats"] / 2 for s in states]

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(states))
    w = 0.35
    bars1 = ax.bar(x - w/2, dem_pcts,    w, label="Dem Vote Share",  color=DEM_C, alpha=0.85)
    bars2 = ax.bar(x + w/2, seat_shares, w, label="Dem Seat Share", color=DEM_C, alpha=0.4,
                   edgecolor=DEM_C, linewidth=1.5)

    ax.axhline(0.5, color="black", lw=1, ls="--", label="50 % line")
    for bar, v in zip(bars1, dem_pcts):
        ax.text(bar.get_x()+bar.get_width()/2, v+0.015, f"{v:.0%}",
                ha="center", va="bottom", fontsize=8)
    for bar, v in zip(bars2, seat_shares):
        ax.text(bar.get_x()+bar.get_width()/2, v+0.015, f"{v:.0%}",
                ha="center", va="bottom", fontsize=8)

    ax.set_xticks(x); ax.set_xticklabels(states, rotation=20, ha="right")
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Share")
    ax.set_title("Figure A — Democratic Vote Share vs. Seat Share (2024 Two-District States)")
    ax.legend()
    plt.tight_layout()
    return fig


def plot_figure_b(plans_9):
    """Figure B — Grid model seats-votes curve + real state dots."""
    rows, cols, total = 9, 2, 18
    a_counts = list(range(5, 10))   # 5..9 out of 18  (minority to ~50%)
    # Build curve: for each a_count compute P(A wins 2) = P(majority wins both)
    vote_shares, p_sweeps = [], []
    for ac in a_counts:
        c = count_seat_outcomes(rows, cols, ac, plans_9)
        tot = sum(c.values())
        vote_shares.append(ac / total)
        p_sweeps.append(c[2] / tot)

    # Flip for majority: also do a_count 10-13 (>50%)
    # For a_count < 50%, "majority" is Party B; by symmetry P(B wins 2) = P(A wins 0)
    full_vs, full_ps = [], []
    for ac in range(2, 10):
        c = count_seat_outcomes(rows, cols, ac, plans_9)
        tot = sum(c.values())
        full_vs.append(ac / total)
        full_ps.append(c[0] / tot)   # P(A wins 0) = P(B wins both) when a<50%

    for ac in range(9, 14):
        c = count_seat_outcomes(rows, cols, ac, plans_9)
        tot = sum(c.values())
        full_vs.append(ac / total)
        full_ps.append(c[2] / tot)

    combined = sorted(zip(full_vs, full_ps))
    cvs = [x[0] for x in combined]
    cps = [x[1] for x in combined]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(cvs, cps, color=ORANGE, lw=2.5, label="Grid model P(majority wins both)")
    ax.axhline(0.5, color="gray", lw=0.8, ls=":")
    ax.axvline(0.5, color="gray", lw=0.8, ls=":")

    # Real state dots
    for name in STATE_ORDER:
        s  = TWO_DISTRICT_STATES_2024[name]
        sw = s["sw"]
        # Plot from majority-party perspective
        if s["dem_seats"] == 2:
            vx = sw["dem_pct"] / 100
            vy = 1.0
            col = DEM_C
        else:
            vx = sw["rep_pct"] / 100
            vy = 1.0
            col = REP_C
        ax.scatter(vx, vy, color=col, s=90, zorder=5)
        ax.annotate(name[:4], (vx, vy), textcoords="offset points",
                    xytext=(4, 4), fontsize=7, color=col)

    ax.set_xlim(0.1, 0.9); ax.set_ylim(-0.05, 1.15)
    ax.set_xlabel("Majority-party vote share (statewide)")
    ax.set_ylabel("P(majority party wins both seats)")
    ax.set_title("Figure B — Grid Model Seats-Votes Curve with 2024 Real States Overlaid")
    dem_patch = mpatches.Patch(color=DEM_C, label="Dem-majority state")
    rep_patch = mpatches.Patch(color=REP_C, label="Rep-majority state")
    ax.legend(handles=[dem_patch, rep_patch,
                        plt.Line2D([0],[0],color=ORANGE,lw=2,label="Grid model curve")])
    plt.tight_layout()
    return fig


def plot_figure_c():
    """Figure C — Efficiency Gap bar chart with Whitford threshold."""
    states = STATE_ORDER
    egs     = [TWO_DISTRICT_STATES_2024[s]["eg"]["eg"] for s in states]
    favors  = [TWO_DISTRICT_STATES_2024[s]["eg"]["favors"] for s in states]
    colors  = [DEM_C if f == "Dem" else REP_C for f in favors]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(states, egs, color=colors, alpha=0.8, edgecolor="white")
    ax.axhline(0.08, color="black", lw=1.5, ls="--", label="|EG| = 8% threshold (Whitford v. Gill)")
    ax.set_ylim(0, 0.30)
    ax.set_ylabel("Efficiency Gap (|EG|)")
    ax.set_title("Figure C — Efficiency Gap for 2024 Two-District States")
    ax.set_xticklabels(states, rotation=20, ha="right")
    for bar, eg in zip(bars, egs):
        ax.text(bar.get_x()+bar.get_width()/2, eg+0.003, f"{eg:.4f}",
                ha="center", va="bottom", fontsize=8)
    dem_p = mpatches.Patch(color=DEM_C, label="Favors Democrats")
    rep_p = mpatches.Patch(color=REP_C, label="Favors Republicans")
    ax.legend(handles=[dem_p, rep_p,
                        plt.Line2D([0],[0], color="black", ls="--", lw=1.5,
                                   label="8% threshold (Whitford)")], fontsize=8)
    plt.tight_layout()
    return fig


def plot_figure_d():
    """Figure D — New Hampshire partisan symmetry visual."""
    nh = TWO_DISTRICT_STATES_2024["New Hampshire"]
    d1_orig  = nh["d"][0]["dem_pct"]   # 54.03%
    d2_orig  = nh["d"][1]["dem_pct"]   # 52.89%
    sym = nh["sym"]
    # After mirror: Dem percentages drop by delta
    d1_m = float(sym["after_mirror"].split(",")[0])  # 47.1%
    d2_m = float(sym["after_mirror"].split(",")[1])  # 46.0%

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    def draw_districts(ax, pcts, title, winner_label):
        for i, pct in enumerate(pcts):
            winner = "D" if pct > 50 else "R"
            fill = DEM_C if winner == "D" else REP_C
            rect = plt.Rectangle((i*1.2, 0), 1, 1, color=fill, alpha=0.8)
            ax.add_patch(rect)
            ax.text(i*1.2+0.5, 0.55, f"D: {pct:.1f}%", ha="center", fontsize=11,
                    color="white", fontweight="bold")
            ax.text(i*1.2+0.5, 0.35, f"R: {100-pct:.1f}%", ha="center", fontsize=10,
                    color="white")
            ax.text(i*1.2+0.5, 0.15, f"{'Dem' if winner=='D' else 'Rep'} wins",
                    ha="center", fontsize=9, color="white", fontstyle="italic")
        ax.set_xlim(-0.1, 2.5); ax.set_ylim(0, 1.3)
        ax.axis("off")
        ax.set_title(title, fontsize=11, pad=8)
        ax.text(1.1, 1.15, winner_label, ha="center", fontsize=10, fontweight="bold")

    draw_districts(axes[0], [d1_orig, d2_orig],
                   "Actual: Dems win 53.47% statewide", "Result: 2D – 0R")
    draw_districts(axes[1], [d1_m, d2_m],
                   "Mirrored: Reps win 46.53% statewide", "Result: 0D – 2R  ✓ Symmetric")

    fig.suptitle("Figure D — New Hampshire Partisan Symmetry\n"
                 "The map treats both parties equally: flip the vote shares and the seat outcome flips too.",
                 fontsize=11)
    plt.tight_layout()
    return fig

# ═══════════════════════════════════════════════════════════════════════════
# 6.  MODE 2 VISUALIZATIONS  (grid simulator)
# ═══════════════════════════════════════════════════════════════════════════

def plot_district_plans_grid(plans, rows, cols, max_plans=9):
    n = min(max_plans, len(plans))
    ncols = min(3, n); nrows = math.ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols*2.4, nrows*rows*0.6+0.8))
    axes = np.array(axes).flatten()
    for i in range(n):
        d1, _ = plans[i]; ax = axes[i]
        grid = np.zeros((rows, cols), dtype=int)
        for r, c in d1: grid[r][c] = 1
        cmap = matplotlib.colors.ListedColormap([REP_C, DEM_C])
        ax.imshow(grid, cmap=cmap, vmin=0, vmax=1, aspect="equal")
        ax.set_title(f"Plan {i+1}", fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
        for x in np.arange(-0.5, cols, 1): ax.axvline(x, color="white", lw=1.5)
        for y in np.arange(-0.5, rows, 1): ax.axhline(y, color="white", lw=1.5)
    for j in range(n, len(axes)): axes[j].set_visible(False)
    patches = [mpatches.Patch(color=DEM_C, label="District 1"),
               mpatches.Patch(color=REP_C, label="District 2")]
    fig.legend(handles=patches, loc="lower center", ncol=2, fontsize=9)
    fig.suptitle(f"Valid Plans: {cols}×{rows} grid  (showing {n} of {len(plans)})",
                 fontsize=11, y=1.01)
    plt.tight_layout()
    return fig


def plot_seats_votes_curve(df, rows, cols, ax=None):
    if ax is None: fig, ax = plt.subplots(figsize=(7, 5))
    g = df.groupby("vote_share_a")["seat_share_a"].agg(["mean","std"]).reset_index()
    ax.fill_between(g["vote_share_a"],
                    (g["mean"]-g["std"]).clip(0,1),(g["mean"]+g["std"]).clip(0,1),
                    alpha=0.2, color=DEM_C)
    ax.plot(g["vote_share_a"], g["mean"], color=DEM_C, lw=2.5, label="Mean seat share (A)")
    ax.plot([0,1],[0,1],"k--",lw=1.2, label="Proportionality")
    ax.axvline(0.5,color="gray",lw=0.8,ls=":")
    ax.axhline(0.5,color="gray",lw=0.8,ls=":")
    ax.set_xlim(0,1); ax.set_ylim(-0.05,1.05)
    ax.set_xlabel("Party A vote share"); ax.set_ylabel("Party A seat share")
    ax.set_title(f"Seats-Votes Curve  ({cols}×{rows} grid)"); ax.legend(fontsize=8)
    return ax


def plot_eg_dist(df, rows, cols, ax=None):
    if ax is None: fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(df["efficiency_gap"], bins=30, ax=ax, color=DEM_C, alpha=0.7, kde=True)
    ax.axvline(0, color="black", lw=1.5, ls="--", label="EG = 0  (neutral)")
    ax.axvline(0.08, color=REP_C, lw=1.2, ls=":", label="±8% threshold")
    ax.axvline(-0.08, color=REP_C, lw=1.2, ls=":")
    ax.set_xlabel("Efficiency Gap"); ax.set_ylabel("Count")
    ax.set_title(f"EG Distribution  ({cols}×{rows} grid)"); ax.legend(fontsize=8)
    return ax


def plot_outcome_heatmap(df, rows, cols, ax=None):
    if ax is None:
        fig, ax = plt.subplots(figsize=(max(6, df["plan_id"].nunique()*0.5+2), 5))
    pivot = df.pivot_table(index="vote_share_a", columns="plan_id",
                           values="seat_share_a", aggfunc="mean")
    sns.heatmap(pivot, ax=ax, cmap="RdBu", center=0.5, vmin=0, vmax=1,
                linewidths=0.3, cbar_kws={"label":"Mean seat share (A)"})
    ax.set_xlabel("Plan ID"); ax.set_ylabel("Party A vote share")
    ax.set_title(f"Seat Share by Vote Share & Plan  ({cols}×{rows} grid)")
    ax.tick_params(axis="x", labelsize=7)
    return ax


def plot_mode2_dashboard(df, rows, cols):
    fig = plt.figure(figsize=(14, 9))
    gs = GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.38)
    plot_seats_votes_curve(df, rows, cols, ax=fig.add_subplot(gs[0,0]))
    plot_eg_dist(df, rows, cols,           ax=fig.add_subplot(gs[0,1]))
    plot_outcome_heatmap(df, rows, cols,   ax=fig.add_subplot(gs[1,0]))
    ax = fig.add_subplot(gs[1,1])
    outcome_pcts = df["seats_a"].value_counts(normalize=True).sort_index()*100
    colors = [REP_C, GRAY, DEM_C]
    ax.bar(outcome_pcts.index, outcome_pcts.values,
           color=[colors[i] for i in outcome_pcts.index], alpha=0.85)
    ax.set_xticks([0,1,2])
    ax.set_xticklabels(["A wins 0", "Split 1-1", "A wins 2"])
    ax.set_ylabel("% of outcomes"); ax.set_title("Overall Seat Outcome Distribution")
    fig.suptitle(f"Grid Simulator Dashboard — {cols}×{rows} grid\n"
                 f"({df['plan_id'].nunique()} valid plans, {len(df):,} observations)",
                 fontsize=12, fontweight="bold")
    return fig

# ═══════════════════════════════════════════════════════════════════════════
# 7.  MODE 2 REPORTING
# ═══════════════════════════════════════════════════════════════════════════

def print_metrics_report(df, rows, cols, a_count):
    total = rows * cols
    vote_share_a = a_count / total
    section(f"Grid Metrics — {cols}×{rows} grid  |  A={a_count} cells ({vote_share_a:.1%})"
            f"  B={total-a_count} cells ({1-vote_share_a:.1%})")
    pcts = df["seats_a"].value_counts(normalize=True).sort_index()*100
    labels = {0:"A loses both", 1:"1-1 split", 2:"A wins both"}
    print(f"\n  Plans analysed: {df['plan_id'].nunique()}"
          f"   Observations: {len(df):,}\n")
    print("  Seat outcomes for Party A:")
    for seats, pct in pcts.items():
        print(f"    {seats} seats  ({labels[seats]:<14})  {pct:5.1f}%  {'█'*int(pct/2)}")
    print(f"\n  Efficiency Gap  (mean ± SD):  "
          f"{df['efficiency_gap'].mean():+.3f} ± {df['efficiency_gap'].std():.3f}")
    print(f"  EG range:                     "
          f"[{df['efficiency_gap'].min():+.3f}, {df['efficiency_gap'].max():+.3f}]")
    print(f"  |EG| > 8% in:                "
          f"{(df['efficiency_gap'].abs()>0.08).mean():.1%} of outcomes")
    bias = partisan_bias(df)
    if not np.isnan(bias):
        print(f"  Partisan bias at ~50% votes:  {bias:+.3f}")
    print(f"  Mean-median diff (mean):      {df['mean_median_diff'].mean():+.4f}")

# ═══════════════════════════════════════════════════════════════════════════
# 8.  MAIN
# ═══════════════════════════════════════════════════════════════════════════

def run_state_analysis():
    print(textwrap.dedent("""
  ┌─────────────────────────────────────────────────────────────────────┐
  │   2024 Two-District State Analysis  (Paper Sections 1–3)           │
  │   Reproduces Tables 1, 2, 3 and adds a grid-model comparison.      │
  └─────────────────────────────────────────────────────────────────────┘
    """).strip())
    print_table_1()
    print_table_2()
    print_table_3()
    plans_9 = print_grid_predictions()

    show = input("\n  Show charts (Figures A–D)? [Y/n]: ").strip().lower()
    if show != "n":
        print("  Generating Figure A …")
        plot_figure_a(); plt.show()
        print("  Generating Figure B (this computes the full seats-votes curve — may take ~30 s) …")
        fig_b = plot_figure_b(plans_9); plt.show()
        print("  Generating Figure C …")
        plot_figure_c(); plt.show()
        print("  Generating Figure D …")
        plot_figure_d(); plt.show()

    if input("\n  Export Table 2 data to CSV? [y/N]: ").strip().lower() == "y":
        rows_out = []
        for name in STATE_ORDER:
            e = TWO_DISTRICT_STATES_2024[name]["eg"]
            sw = TWO_DISTRICT_STATES_2024[name]["sw"]
            rows_out.append({"state": name, **sw, **e})
        pd.DataFrame(rows_out).to_csv("state_analysis_2024.csv", index=False)
        print("  Saved → state_analysis_2024.csv")


def run_grid_simulator():
    print(textwrap.dedent("""
  ┌─────────────────────────────────────────────────────────────────────┐
  │   Interactive Grid Simulator  (Paper Section 4 — Grid Models)      │
  │   Enumerates all valid connected 2-district plans for a 2×r grid   │
  │   and computes gerrymandering metrics across all vote arrangements. │
  └─────────────────────────────────────────────────────────────────────┘
    """).strip())
    default_splits = {3:[3,4], 5:[5,6,7], 7:[7,8,9,10], 9:[9,10,11,12,13]}
    while True:
        raw = input("\n  Enter rows r  (3 / 5 / 7 / 9,  or 0 to return): ").strip()
        if raw == "0": break
        try: r = int(raw)
        except ValueError: print("  Enter an integer."); continue
        if r not in (3,5,7,9): print("  r must be 3, 5, 7, or 9."); continue

        rows, cols = r, 2
        print(f"\n  Building plans for {cols}×{rows} grid …", end=" ", flush=True)
        plans = generate_all_plans(rows, cols)
        print(f"{len(plans)} valid plans found.")

        if input("  Show district maps? [y/N]: ").strip().lower() == "y":
            plot_district_plans_grid(plans, rows, cols); plt.show()

        splits = default_splits[rows]
        custom = input(f"  a_count values to test {splits}, or Enter to accept: ").strip()
        if custom:
            try:
                splits = [int(x) for x in custom.split(",") if 0 < int(x) < rows*cols]
            except ValueError:
                pass

        all_dfs = []
        for a_count in splits:
            print(f"  Computing metrics for a_count={a_count} …", end=" ", flush=True)
            df = compute_full_metrics(rows, cols, a_count, plans)
            all_dfs.append(df)
            print("done.")
            print_metrics_report(df, rows, cols, a_count)

        combined = pd.concat(all_dfs, ignore_index=True)
        if input("\n  Show dashboard? [Y/n]: ").strip().lower() != "n":
            plot_mode2_dashboard(combined, rows, cols); plt.show()
        if input("  Export to CSV? [y/N]: ").strip().lower() == "y":
            path = f"grid_{cols}x{rows}_results.csv"
            combined.to_csv(path, index=False)
            print(f"  Saved → {path}")


def main():
    print(textwrap.dedent("""
╔══════════════════════════════════════════════════════════════════════════╗
║   Modeling Redistricting in Two-District States                         ║
║   Martin Kapiti — September 2025                                        ║
╚══════════════════════════════════════════════════════════════════════════╝

  [1]  Analyze 2024 Two-District States  (Tables 1–3 + Figures A–D)
  [2]  Interactive Grid Simulator        (2×r grid, all valid plans)
  [0]  Quit
    """).strip())
    while True:
        choice = input("\n  Select: ").strip()
        if choice == "0": break
        elif choice == "1": run_state_analysis()
        elif choice == "2": run_grid_simulator()
        else: print("  Enter 0, 1, or 2.")
    print("\n  Done.\n")


if __name__ == "__main__":
    main()

"""
metrics.py
==========
All gerrymandering metrics: efficiency gap, wasted votes, seat outcomes.

Two entry points:
  count_seat_outcomes()   → fast version, just counts wins (used for predictions)
  compute_full_metrics()  → full DataFrame with EG per row (used for detailed charts)
"""

from itertools import combinations
import numpy as np
import pandas as pd


# ─── Wasted votes ─────────────────────────────────────────────────────────────

def wasted_votes(votes_for_party, district_total_votes):
    """
    Votes that didn't change the outcome:
      - Losing party: ALL their votes are wasted.
      - Winning party: votes beyond the 50%+1 threshold are wasted.
    """
    threshold = district_total_votes // 2 + 1
    if votes_for_party >= threshold:
        return votes_for_party - threshold   # surplus / wasted winning votes
    else:
        return votes_for_party               # all losing votes are wasted


def efficiency_gap(d1_votes_a, d2_votes_a, district_size):
    """
    EG = (wasted_A - wasted_B) / total_votes
    Positive → map favours Party B.  Negative → map favours Party A.
    """
    d1_b = district_size - d1_votes_a
    d2_b = district_size - d2_votes_a
    wa = wasted_votes(d1_votes_a, district_size) + wasted_votes(d2_votes_a, district_size)
    wb = wasted_votes(d1_b, district_size)       + wasted_votes(d2_b, district_size)
    return (wa - wb) / (district_size * 2)


# ─── Grid seat-outcome counting ───────────────────────────────────────────────

def count_seat_outcomes(rows, cols, a_count, plans):
    """
    Fast counter: return {0: n, 1: n, 2: n} where keys are seats won by Party A.

    Iterates over every (vote arrangement, district plan) pair and tallies
    how many times Party A wins 0, 1, or 2 seats.
    """
    total       = rows * cols
    dist_size   = total // 2
    majority    = dist_size // 2 + 1

    cell_list   = [(r, c) for r in range(rows) for c in range(cols)]
    cell_index  = {cell: i for i, cell in enumerate(cell_list)}
    plan_index  = [
        ([cell_index[c] for c in d1], [cell_index[c] for c in d2])
        for d1, d2 in plans
    ]

    counts = {0: 0, 1: 0, 2: 0}
    for a_cells in combinations(range(total), a_count):
        a_set = set(a_cells)
        for d1_idx, d2_idx in plan_index:
            d1_a  = sum(1 for i in d1_idx if i in a_set)
            d2_a  = sum(1 for i in d2_idx if i in a_set)
            seats = int(d1_a >= majority) + int(d2_a >= majority)
            counts[seats] += 1

    return counts


def compute_full_metrics(rows, cols, a_count, plans):
    """
    Full version: returns a pandas DataFrame with one row per (arrangement, plan).
    Slower than count_seat_outcomes() but supports EG distribution charts, etc.
    """
    total       = rows * cols
    dist_size   = total // 2
    majority    = dist_size // 2 + 1
    vote_share  = a_count / total

    cell_list  = [(r, c) for r in range(rows) for c in range(cols)]
    cell_index = {cell: i for i, cell in enumerate(cell_list)}
    plan_index = [
        ([cell_index[c] for c in d1], [cell_index[c] for c in d2])
        for d1, d2 in plans
    ]

    records = []
    for a_cells in combinations(range(total), a_count):
        a_set = set(a_cells)
        for pid, (d1_idx, d2_idx) in enumerate(plan_index):
            d1_a  = sum(1 for i in d1_idx if i in a_set)
            d2_a  = sum(1 for i in d2_idx if i in a_set)
            seats = int(d1_a >= majority) + int(d2_a >= majority)
            eg    = efficiency_gap(d1_a, d2_a, dist_size)
            vs1   = d1_a / dist_size
            vs2   = d2_a / dist_size
            records.append({
                "plan_id":        pid,
                "vote_share_a":   round(vote_share, 4),
                "seats_a":        seats,
                "seat_share_a":   seats / 2,
                "efficiency_gap": round(eg, 4),
                "mean_median_diff": round((vs1 + vs2) / 2 - vote_share, 4),
            })

    return pd.DataFrame(records)


def partisan_bias(df):
    """
    Seat-share advantage for Party A at a ~50% vote share.
    Positive = A is over-represented at 50%; negative = under-represented.
    """
    near_50 = df[np.abs(df["vote_share_a"] - 0.5) < 0.02]
    if near_50.empty:
        return float("nan")
    return near_50["seat_share_a"].mean() - 0.5

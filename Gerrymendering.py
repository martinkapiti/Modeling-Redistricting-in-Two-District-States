from itertools import combinations
from collections import deque


def get_neighbors(cell, rows, cols):
    
    r, c = cell
    neighbors = []
    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbors.append((nr, nc))
    return neighbors


def is_connected(cells, rows, cols):
    
    if not cells:
        return False
    cells = set(cells)  # ensure set
    start = next(iter(cells))
    visited = {start}
    queue = [start]
    while queue:
        current = queue.pop()
        for nbr in get_neighbors(current, rows, cols):
            if nbr in cells and nbr not in visited:
                visited.add(nbr)
                queue.append(nbr)
    return visited == cells

# Plan generation

def generate_all_plans(rows, cols=2):
    """Generate all unique valid 2-district plans for a rows x cols grid.

    Conditions:
    - Total cells must be ≡ 2 (mod 4).
    - Each plan is a pair (district1, district2) of *sets* of (r,c) cells.
    - Each district has the same number of cells (half the grid).
    - Each district must be 4-connected.
    - Plans that differ only by swapping district1/district2 are counted once.
    """
    total_cells = rows * cols
    if total_cells % 4 != 2:
        raise ValueError("Total number of cells must be ≡ 2 mod 4 (i.e., rows must be odd when cols=2).")

    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    half = total_cells // 2
    valid_plans = []
    seen = set()  # track complements to avoid duplicates

    for combo in combinations(all_cells, half):
        d1 = set(combo)
        d2 = set(all_cells) - d1

        # skip if we already saw this plan (or its complement)
        key1 = frozenset(d1)
        key2 = frozenset(d2)
        if key1 in seen or key2 in seen:
            continue

        if is_connected(d1, rows, cols) and is_connected(d2, rows, cols):
            valid_plans.append((d1, d2))
            seen.add(key1)
            seen.add(key2)

    return valid_plans


# Outcome simulation

def count_a_wins_for_grid(rows, cols=2, a_count=None, plans=None, verbose=False):

    total_cells = rows * cols
    if a_count is None:
        a_count = total_cells // 2  # half the cells

    # Generate/copy plans
    if plans is None:
        plans = generate_all_plans(rows, cols)

    # map cells to linear indices for efficient combination enumeration
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    cell_to_idx = {cell: i for i, cell in enumerate(cells)}

    # Precompute plans as index lists
    plan_idx = []
    all_idx = list(range(total_cells))
    for d1, d2 in plans:
        d1_idx = [cell_to_idx[c] for c in d1]
        d2_idx = [cell_to_idx[c] for c in d2]
        plan_idx.append((d1_idx, d2_idx))

    outcome_counts = {0:0, 1:0, 2:0}

    majority_needed = (len(plan_idx[0][0]) // 2) + 1  # r is odd so integer majority

    for a_cells in combinations(all_idx, a_count):
        a_set = set(a_cells)
        for d1_idx, d2_idx in plan_idx:
            d1_a = sum(1 for i in d1_idx if i in a_set)
            d2_a = sum(1 for i in d2_idx if i in a_set)
            d1_win = d1_a >= majority_needed
            d2_win = d2_a >= majority_needed
            seats_won = int(d1_win) + int(d2_win)
            outcome_counts[seats_won] += 1
            if verbose:
                print(f"A={sorted(a_set)} | D1={d1_idx} A={d1_a} | D2={d2_idx} A={d2_a} -> {seats_won}")

    return outcome_counts


def ascii_plan(rows, cols, d1):
    """Return a string with grid showing District1=#, District2=."""
    grid = [['.' for _ in range(cols)] for _ in range(rows)]
    for (r, c) in d1:
        grid[r][c] = '#'
    return '\n'.join(' '.join(row) for row in grid)


def main():
    print("Redistricting simulator for 2 x r grids (r odd, 3-9). Enter 0 to quit.")
    while True:
        raw = input("\nEnter number of rows r (3,5,7,9 or 0 to quit): ").strip()
        if raw == '0':
            break
        try:
            r = int(raw)
        except ValueError:
            print("Please enter an integer.")
            continue
        if r < 3 or r > 9 or (r % 2 == 0):
            print("r must be odd and between 3 and 9 (inclusive). Try again.")
            continue

        rows, cols = r, 2
        total_cells = rows * cols
        print(f"\nBuilding plans for grid {cols}x{rows} ({total_cells} cells)...")
        plans = generate_all_plans(rows, cols)
        print(f"Found {len(plans)} valid connected 2-district plans.")

        # optional: show first few plans visually
        show = input("Show first few plans? [y/N]: ").strip().lower() == 'y'
        if show:
            max_show = min(5, len(plans))
            for i in range(max_show):
                d1, d2 = plans[i]
                print(f"\nPlan {i+1}:")
                print(ascii_plan(rows, cols, d1))

        # Simulate outcomes with Party A occupying half the cells
        a_count = total_cells // 2
        print("\nSimulating all A placements (this may take a moment)...")
        outcomes = count_a_wins_for_grid(rows, cols, a_count=a_count, plans=plans)

        total_sims = sum(outcomes.values())
        expected = len(plans) * len(list(combinations(range(total_cells), a_count)))
        print("\nResults:")
        print(f"  Total simulations run: {total_sims} (expected {expected})")
        for seats in sorted(outcomes):
            print(f"  A wins {seats} seat(s): {outcomes[seats]} outcomes")

    print("\nDone.")


if __name__ == "__main__":
    main()

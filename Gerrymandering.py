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
    cells = set(cells)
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


def generate_all_plans(rows, cols=2):
    total_cells = rows * cols
    if total_cells % 4 != 2:
        raise ValueError("Total number of cells must be ≡ 2 mod 4 (rows odd for 2 cols).")

    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    half = total_cells // 2
    valid_plans = []
    seen = set()

    for combo in combinations(all_cells, half):
        d1 = set(combo)
        d2 = set(all_cells) - d1

        key1 = frozenset(d1)
        key2 = frozenset(d2)
        if key1 in seen or key2 in seen:
            continue

        if is_connected(d1, rows, cols) and is_connected(d2, rows, cols):
            valid_plans.append((d1, d2))
            seen.add(key1)
            seen.add(key2)

    return valid_plans


def count_a_wins_for_grid(rows, cols=2, a_count=None, plans=None, verbose=False):
    total_cells = rows * cols
    if a_count is None:
        a_count = total_cells // 2  # default half votes

    if plans is None:
        plans = generate_all_plans(rows, cols)

    cells = [(r, c) for r in range(rows) for c in range(cols)]
    cell_to_idx = {cell: i for i, cell in enumerate(cells)}

    plan_idx = []
    all_idx = list(range(total_cells))
    for d1, d2 in plans:
        d1_idx = [cell_to_idx[c] for c in d1]
        d2_idx = [cell_to_idx[c] for c in d2]
        plan_idx.append((d1_idx, d2_idx))

    outcome_counts = {0:0, 1:0, 2:0}

    majority_needed = (len(plan_idx[0][0]) // 2) + 1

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


def get_key_vote_splits(rows):
    """Return list of important 'a_count' vote splits for given rows (2xrows grid)."""
    # Define for specific grid sizes based on your idea
    if rows == 3:
        return [4]  # a=4,b=2 for 6 cells total
    elif rows == 5:
        return [6,7]  # a=6,b=4 and a=7,b=3 for 10 cells total
    elif rows == 7:
        return [8,9,10]  # example splits for 14 cells
    elif rows == 9:
        return [11,12,13]  # example splits for 18 cells
    else:
        # Default to half cells
        return [rows]  # half of 2*rows


def ascii_plan(rows, cols, d1):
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

        show = input("Show first few plans? [y/N]: ").strip().lower() == 'y'
        if show:
            max_show = min(5, len(plans))
            for i in range(max_show):
                d1, d2 = plans[i]
                print(f"\nPlan {i+1}:")
                print(ascii_plan(rows, cols, d1))

        key_splits = get_key_vote_splits(rows)
        print(f"\nSimulating vote splits a_count={key_splits}...")
        combined_outcomes = {0:0, 1:0, 2:0}
        total_simulations = 0

        for a_count in key_splits:
            outcomes = count_a_wins_for_grid(rows, cols, a_count=a_count, plans=plans)
            sims_for_split = sum(outcomes.values())
            total_simulations += sims_for_split
            for seats in combined_outcomes:
                combined_outcomes[seats] += outcomes.get(seats, 0)

            print(f"\nResults for a_count={a_count} ({total_cells - a_count} votes for B):")
            for seats in sorted(outcomes):
                print(f"  A wins {seats} seat(s): {outcomes[seats]} outcomes")

        print("\nCombined results across all key vote splits:")
        for seats in sorted(combined_outcomes):
            print(f"  A wins {seats} seat(s): {combined_outcomes[seats]} outcomes")

        print(f"\nTotal simulations run: {total_simulations}")

    print("\nDone.")


if __name__ == "__main__":
    main()

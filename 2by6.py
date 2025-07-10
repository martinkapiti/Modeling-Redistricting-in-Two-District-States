TOTAL_CELLS = 6

valid_plans = [
    [0, 1, 2],  # Left three cells as one district
    [0, 1, 2],  # Top row - same here for simplicity
    [0, 1, 3],  # L-shaped example with valid cells
]

def generate_combinations(arr, k):
    if k == 0:
        return [[]]
    if not arr:
        return []
    with_first = generate_combinations(arr[1:], k-1)
    for subset in with_first:
        subset.insert(0, arr[0])
    without_first = generate_combinations(arr[1:], k)
    return with_first + without_first

def count_a_wins(plans, a_count):
    outcome_counts = {0: 0, 1: 0, 2: 0}
    all_indices = list(range(TOTAL_CELLS))
    a_combos = generate_combinations(all_indices, a_count)

    for a_cells in a_combos:
        a_set = set(a_cells)  # Use a set for fast lookup

        for plan in plans:
            district1 = plan
            district2 = [i for i in all_indices if i not in district1]

            # Count 'a's in each district
            d1_a = sum(1 for c in district1 if c in a_set)
            d2_a = sum(1 for c in district2 if c in a_set)

            # Check if district wins (majority 'a's)
            d1_win = d1_a > len(district1) // 2
            d2_win = d2_a > len(district2) // 2

            seats_won = int(d1_win) + int(d2_win)
            outcome_counts[seats_won] += 1

    return outcome_counts


if __name__ == "__main__":
    results = count_a_wins(valid_plans, a_count=3)  # Example: placing 3 'a's
    print("Outcome Counts:")
    for key in sorted(results.keys()):
        print(f"  'a' wins {key} seats: {results[key]} outcomes")

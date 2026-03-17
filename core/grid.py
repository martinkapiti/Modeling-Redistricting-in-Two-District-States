"""
grid.py
=======
Grid generation and district-plan enumeration.

A "plan" is one way to divide a 2-column grid into two connected districts
of equal size.  This module finds ALL valid plans by exhaustive search.
"""

from itertools import combinations


def get_neighbors(cell, rows, cols):
    """Return the (up to 4) cells that touch `cell` on the grid."""
    r, c = cell
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield (nr, nc)


def is_connected(cells, rows, cols):
    """Return True if every cell in `cells` can be reached from every other."""
    cells = set(cells)
    if not cells:
        return False
    start = next(iter(cells))
    visited, stack = {start}, [start]
    while stack:
        cur = stack.pop()
        for nbr in get_neighbors(cur, rows, cols):
            if nbr in cells and nbr not in visited:
                visited.add(nbr)
                stack.append(nbr)
    return visited == cells


def generate_all_plans(rows, cols=2):
    """
    Return a list of all valid (district_1, district_2) plan pairs.

    Each plan is a tuple of two frozensets of (row, col) cell coordinates.
    Both districts must be connected and contain exactly half the grid cells.
    """
    total     = rows * cols
    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    half      = total // 2
    plans, seen = [], set()

    for combo in combinations(all_cells, half):
        d1 = frozenset(combo)
        if d1 in seen:
            continue
        d2 = frozenset(all_cells) - d1
        if is_connected(d1, rows, cols) and is_connected(d2, rows, cols):
            plans.append((d1, d2))
            seen.add(d1)
            seen.add(d2)   # d2 as district_1 would be the mirror plan

    return plans


def ascii_plan(rows, cols, district_1_cells):
    """Return a simple text drawing of a plan (# = district 1, . = district 2)."""
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    for r, c in district_1_cells:
        grid[r][c] = "#"
    return "\n".join(" ".join(row) for row in grid)

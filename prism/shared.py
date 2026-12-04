"""Binary row queries that reveal both arm losses. Atoms use PRISM's order
(transferred, local); harm is transferred - eps > local. A known row has
one atom, an unknown row has two. Distinct rows can be completed independently.
"""
from collections import defaultdict
from fractions import Fraction


def _check_row(row):
    if len(row) not in (1, 2):
        raise ValueError("A row needs one or two admissible loss pairs")


def cut_bounds(rows, eps=0):
    """Exact minimum joint harm and the common-cut upper bound, in O(n log n)."""
    events = defaultdict(lambda: ([], []))
    contributions = []
    for i, row in enumerate(rows):
        _check_row(row)
        contributions.append([1] * len(row))  # every atom at cut -infinity
        for atom, (transferred, local) in enumerate(row):
            events[transferred - eps][0].append((i, atom))
            events[local][1].append((i, atom))

    low = high = best_low = best_high = len(contributions)

    def update(changes, step):
        nonlocal low, high
        for i, atom in changes:
            row = contributions[i]
            old_low, old_high = min(row), max(row)
            row[atom] += step
            low += min(row) - old_low
            high += max(row) - old_high

    for cut in sorted(events):
        drops, rises = events[cut]
        update(drops, -1)  # transferred - eps > cut is false at equality
        best_low, best_high = min(best_low, low), min(best_high, high)
        update(rises, 1)   # local < cut becomes true only after equality
    return best_low, best_high


def mixed_cut_bound(rows, cut_weights, eps=0):
    """Verify a specified mixture exactly. Floor the result to bound joint harm.

    cut_weights contains (cut, nonnegative integer weight) pairs. Integer
    weights represent any rational distribution without a floating-point LP.
    """
    cut_weights = tuple(cut_weights)
    if any(not isinstance(w, int) or w < 0 for _, w in cut_weights):
        raise ValueError("Cut weights must be nonnegative integers")
    mass = sum(w for _, w in cut_weights)
    if not mass:
        raise ValueError("A cut mixture needs positive total weight")
    numerator = 0
    for row in rows:
        _check_row(row)
        numerator += max(
            sum(w * (int(transferred - eps > cut) + int(local < cut))
                for cut, w in cut_weights)
            for transferred, local in row
        )
    return Fraction(numerator, mass)

"""Specification oracle derived from docs/teoria.md. No imports from PRISM."""
from math import inf


def matched_count(left, right, margin):
    """Match the smallest remaining opponent to the weakest row that beats it."""
    opponents = sorted(right)
    matched = 0
    for loss in sorted(left):
        if matched < len(opponents) and loss - margin > opponents[matched]:
            matched += 1
    return matched


def verification_costs(intervals, truth, prices, margin, h, fraction, budget):
    """Enumerate information states. fraction and budget are exact Fractions."""
    n = len(truth) // 2
    certify = refute = partial = inf
    p, q = fraction.as_integer_ratio()
    b, d = budget.as_integer_ratio()
    for mask in range(1 << (2 * n)):
        cost = sum(c for i, c in enumerate(prices) if mask & (1 << i))
        if cost >= max(certify, refute, partial):
            continue
        limits = [(x, x) if mask & (1 << i) else interval
                  for i, (x, interval) in enumerate(zip(truth, intervals))]
        left_hi = [hi for _, hi in limits[:n]]
        right_lo = [lo for lo, _ in limits[n:]]
        worst = matched_count(left_hi, right_lo, margin)
        if worst <= h:
            certify = min(certify, cost)
        best = matched_count([lo for lo, _ in limits[:n]], [hi for _, hi in limits[n:]], margin)
        if best > h:
            refute = min(refute, cost)
        diagonal = sum(a - margin > c for a, c in zip(left_hi, right_lo))
        # Reserve the mandatory diagonal mass and optimize the residual coupling.
        if d * ((q - p) * diagonal + p * worst) <= b * q:
            partial = min(partial, cost)
    return certify, refute, partial

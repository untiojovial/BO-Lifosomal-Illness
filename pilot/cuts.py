"""Finite-panel certificates. This module receives only current integer bounds."""

from .common import EPS, H, N


def max_harm(a, b, eps=EPS):
    cuts = [v - eps for v in a] + list(b)
    return min(len(a), *(sum(x > t + eps for x in a) + sum(y < t for y in b) for t in cuts))


def witness(bounds, exact=None, eps=EPS, h=H):
    """Cheapest unit-price witness. With exact=None use only favourable endpoints."""
    n = len(bounds) // 2
    worst = [hi for _, hi in bounds[:n]] + [lo for lo, _ in bounds[n:]]
    dest = (
        [lo for lo, _ in bounds[:n]] + [hi for _, hi in bounds[n:]]
        if exact is None
        else list(exact)
    )
    cuts = {v - eps if i < n else v for vals in (worst, dest) for i, v in enumerate(vals)}
    cuts.update([min(cuts) - 1, max(cuts) + 1])
    best = None
    for t in sorted(cuts):

        def counted(i, v):
            return v > t + eps if i < n else v < t

        active = [i for i, v in enumerate(worst) if counted(i, v)]
        ids = [i for i in active if not counted(i, dest[i])]
        k = max(0, len(active) - h)
        if k <= len(ids):
            choice = (k, tuple(ids[:k]), t)
            if best is None or choice < best:
                best = choice
    return best


def run_gate(initial, reveal, order=None):
    """Only the callback can obtain a new exact value, one row per call."""
    bounds = list(initial)
    steps = []
    while True:
        best = witness(bounds)
        upper = max_harm([hi for _, hi in bounds[:N]], [lo for lo, _ in bounds[N:]])
        step = dict(upper=upper, possible_cost=None if best is None else best[0])
        steps.append(step)
        if best is None or best[0] == 0:
            return dict(
                accept=best is not None, cut=None if best is None else best[2], trace=steps
            )
        idx = (
            best[1][0] if order is None else next(i for i in order if bounds[i][0] != bounds[i][1])
        )
        value = reveal(idx)
        if not bounds[idx][0] <= value <= bounds[idx][1]:
            raise ValueError("Exact value outside the preregistered interval")
        bounds[idx] = (value, value)
        step.update(row=idx, observed=value)

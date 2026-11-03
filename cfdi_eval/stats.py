"""Statistics for repeated trials: Wilson intervals, unbiased pass@k and pass^k, and a task-level bootstrap."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

Z95 = 1.959963984540054


def wilson_interval(successes: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion. Returns (0, 1) when n = 0."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased probability that at least one of k samples (drawn without replacement from n) passes."""
    _check(n, c, k)
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """Unbiased probability that all k samples (drawn without replacement from n) pass (tau-bench pass^k)."""
    _check(n, c, k)
    return math.comb(c, k) / math.comb(n, k)


def _check(n: int, c: int, k: int) -> None:
    if not (0 <= c <= n) or not (1 <= k <= n):
        raise ValueError(f"need 0 <= c <= n and 1 <= k <= n, got n={n} c={c} k={k}")


def task_bootstrap_interval(per_task_rates: Sequence[float], reps: int = 4000, seed: int = 0,
                            level: float = 0.95) -> tuple[float, float]:
    """Percentile interval for the mean of per-task pass rates, resampling tasks with replacement.

    Trials within a task are correlated, so resampling whole tasks gives a more honest interval for the
    aggregate than pooling every trial into one binomial.
    """
    rates = list(per_task_rates)
    if not rates:
        return 0.0, 1.0
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(rates) for _ in rates) / len(rates) for _ in range(reps))
    lo_index = int(((1 - level) / 2) * reps)
    hi_index = min(reps - 1, int((1 - (1 - level) / 2) * reps))
    return means[lo_index], means[hi_index]

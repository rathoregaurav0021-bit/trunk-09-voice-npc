"""Pure-stdlib exact Clopper-Pearson upper confidence bounds for binomial leak rates."""

from __future__ import annotations

import math


def _binom_cdf(k: int, n: int, p: float) -> float:
    """Exact binomial CDF P(X <= k) for X ~ Binomial(n, p) using log-factorials."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    log_p = math.log(p)
    log_q = math.log1p(-p)
    log_n_fact = math.lgamma(n + 1)
    total = 0.0
    for i in range(k + 1):
        log_prob = (
            log_n_fact
            - math.lgamma(i + 1)
            - math.lgamma(n - i + 1)
            + i * log_p
            + (n - i) * log_q
        )
        total += math.exp(log_prob)
    return min(1.0, total)


def clopper_pearson_upper(
    k: int,
    n: int,
    *,
    alpha: float = 0.05,
    two_sided: bool = False,
) -> float:
    """
    Compute exact Clopper-Pearson upper bound on p given k observed leaks in n trials.
    - k=0, n=100, alpha=0.05: 1-sided ~= 0.029513 (2.95%), 2-sided ~= 0.036217 (3.62%).
    - k=0, n=300, alpha=0.05: 1-sided ~= 0.009936 (0.99%), 2-sided ~= 0.012222 (1.22%).
    """
    if n <= 0 or k < 0 or k > n:
        raise ValueError(f"Invalid binomial parameters: k={k}, n={n}")
    if not (0.0 < alpha < 1.0):
        raise ValueError(f"Invalid alpha: {alpha}")
    if k == n:
        return 1.0

    tail = alpha / 2.0 if two_sided else alpha
    if k == 0:
        return 1.0 - (tail ** (1.0 / n))

    lo, hi = k / n, 1.0
    for _ in range(80):
        mid = (lo + hi) * 0.5
        if _binom_cdf(k, n, mid) > tail:
            lo = mid
        else:
            hi = mid
    return (lo + hi) * 0.5


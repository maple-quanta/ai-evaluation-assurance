"""Interval estimation, using only the standard library.

Two methods, both documented, both deterministic:

* :func:`wilson_interval` for a single proportion. Wilson score rather than the
  Wald ("normal approximation to the binomial") interval, because Wald has poor
  coverage at small ``n`` and at proportions near 0 or 1 — exactly the regime
  evaluation results occupy when a failure rate is the quantity of interest.
* :func:`paired_difference_interval` for the difference between two conditions
  measured on the same items, which is the design the Production Evaluation Gap
  requires. The interval on a difference cannot be recovered from the two
  separate intervals, so it is computed from the per-item differences.

Both use the normal quantile from :class:`statistics.NormalDist`. For the paired
interval this is a large-sample approximation; below ``LOW_SAMPLE_THRESHOLD``
the result carries an explicit warning rather than a silently narrow interval.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt
from statistics import NormalDist

LOW_SAMPLE_THRESHOLD = 30
"""Below this many paired observations the normal approximation is unreliable."""


def _z(confidence: float) -> float:
    if not 0 < confidence < 1:
        raise ValueError("confidence must be strictly between 0 and 1")
    return NormalDist().inv_cdf(1 - (1 - confidence) / 2)


@dataclass(frozen=True)
class Interval:
    """A point estimate with an interval and the method that produced it."""

    point: float
    low: float
    high: float
    confidence: float
    method: str
    warnings: tuple[str, ...] = field(default=())

    def as_dict(self) -> dict[str, object]:
        return {
            "point": self.point,
            "low": self.low,
            "high": self.high,
            "confidence": self.confidence,
            "method": self.method,
            "warnings": list(self.warnings),
        }


def wilson_interval(successes: int, n: int, confidence: float = 0.95) -> Interval:
    """Wilson score interval for a binomial proportion.

    Args:
        successes: number of successes observed.
        n: number of trials.
        confidence: interval confidence level, e.g. 0.95.

    Returns:
        An :class:`Interval` whose ``point`` is the raw proportion
        ``successes / n``. The interval is not symmetric about the point, which
        is the property that gives Wilson its better coverage near 0 and 1.

    Raises:
        ValueError: if ``n`` is not positive or ``successes`` is out of range.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= successes <= n:
        raise ValueError("successes must be between 0 and n")

    z = _z(confidence)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z / denom) * sqrt(p * (1 - p) / n + z * z / (4 * n * n))

    warnings: list[str] = []
    if n < 10:
        warnings.append(f"n={n} is very small; the interval is wide and weakly informative")

    return Interval(
        point=p,
        low=max(0.0, centre - half),
        high=min(1.0, centre + half),
        confidence=confidence,
        method="wilson",
        warnings=tuple(warnings),
    )


def paired_difference_interval(
    deltas: list[float], confidence: float = 0.95
) -> Interval:
    """Interval for the mean of per-item differences between two conditions.

    Args:
        deltas: one difference per item, computed on the *same* items measured
            under both conditions.
        confidence: interval confidence level.

    Returns:
        An :class:`Interval` on the mean difference. Where every delta is
        identical the standard error is zero and the interval is a point; that
        is reported honestly rather than widened by fiat.

    Raises:
        ValueError: if fewer than two differences are supplied.
    """
    n = len(deltas)
    if n < 2:
        raise ValueError("at least two paired observations are required")

    mean = sum(deltas) / n
    variance = sum((d - mean) ** 2 for d in deltas) / (n - 1)
    se = sqrt(variance / n)
    z = _z(confidence)

    warnings: list[str] = []
    if n < LOW_SAMPLE_THRESHOLD:
        warnings.append(
            f"n={n} is below {LOW_SAMPLE_THRESHOLD}; the normal approximation "
            "understates interval width, so this interval is optimistic"
        )
    if se == 0:
        warnings.append("zero observed variance; the interval is degenerate")

    return Interval(
        point=mean,
        low=mean - z * se,
        high=mean + z * se,
        confidence=confidence,
        method="paired normal approximation",
        warnings=tuple(warnings),
    )


def intervals_overlap(
    a_low: float, a_high: float, b_low: float, b_high: float
) -> bool:
    """Whether two closed intervals share any point."""
    return a_low <= b_high and b_low <= a_high


def contains(low: float, high: float, value: float) -> bool:
    """Whether a closed interval contains a value."""
    return low <= value <= high

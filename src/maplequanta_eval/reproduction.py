"""Evaluation Reproduction Agreement.

ERA is categorical. There is deliberately no "reproducibility percentage": the
share of results that reproduced is not meaningful across results of differing
importance, and one decisive result that failed to reproduce is not offset by
many trivial ones that did.
"""

from __future__ import annotations

from dataclasses import dataclass

from maplequanta_eval.models.common import ReproductionOutcome
from maplequanta_eval.stats import contains, intervals_overlap


@dataclass(frozen=True)
class EraResult:
    """A reproduction outcome with the deviation that produced it."""

    outcome: ReproductionOutcome
    reported: float | None
    reproduced: float | None
    deviation: float | None
    reason: str | None = None
    detail: str = ""

    @property
    def summary(self) -> str:
        label = self.outcome.value.replace("_", " ").capitalize()
        if self.outcome is ReproductionOutcome.NOT_REPRODUCIBLE:
            return f"{label} — {self.reason}"
        direction = ""
        if self.deviation is not None:
            sign = "+" if self.deviation >= 0 else "−"
            direction = f", {sign}{abs(self.deviation):.4g}"
        return (
            f"{label} (reproduction {self.reproduced:.4g}, "
            f"reported {self.reported:.4g}{direction}). {self.detail}".strip()
        )


def not_reproducible(reason: str, reported: float | None = None) -> EraResult:
    """Record that re-execution was not possible.

    This is a finding, not a gap in the report. It caps evidence at E2 and ECL
    at C2, and where the reason is that the evaluated party declined access,
    that belongs in the executive summary.
    """
    if not reason.strip():
        raise ValueError("a reason is required for a 'not reproducible' outcome")
    return EraResult(
        outcome=ReproductionOutcome.NOT_REPRODUCIBLE,
        reported=reported,
        reproduced=None,
        deviation=None,
        reason=reason,
    )


def assess_reproduction(
    reported_value: float,
    reproduced_value: float,
    reproduced_low: float,
    reproduced_high: float,
    reported_low: float | None = None,
    reported_high: float | None = None,
) -> EraResult:
    """Classify a reproduction attempt.

    Args:
        reported_value: the originally reported point estimate.
        reproduced_value: the point estimate obtained on re-execution.
        reproduced_low: lower bound of the reproduction's interval.
        reproduced_high: upper bound of the reproduction's interval.
        reported_low: lower bound of the original interval, where one was given.
        reported_high: upper bound of the original interval, where one was given.

    Returns:
        An :class:`EraResult`.

    The rule, from ``methodology/metrics.md`` §3:

    * **Reproduced** — the reported point lies inside the reproduction's
      interval, and where the original reported an interval, the reproduction's
      point lies inside that one too.
    * **Partially reproduced** — the intervals overlap but at least one point
      lies outside the other's interval.
    * **Not reproduced** — the intervals do not overlap.

    Where the original reported no interval, only the first test is available;
    the result records that the check was one-sided.
    """
    if reproduced_low > reproduced_high:
        raise ValueError("reproduced_low must not exceed reproduced_high")
    if (reported_low is None) != (reported_high is None):
        raise ValueError("reported_low and reported_high must be provided together")

    deviation = reproduced_value - reported_value
    original_has_interval = reported_low is not None and reported_high is not None

    reported_inside = contains(reproduced_low, reproduced_high, reported_value)

    if original_has_interval:
        assert reported_low is not None and reported_high is not None
        if reported_low > reported_high:
            raise ValueError("reported_low must not exceed reported_high")
        reproduced_inside = contains(reported_low, reported_high, reproduced_value)
        overlap = intervals_overlap(
            reproduced_low, reproduced_high, reported_low, reported_high
        )
        detail = "Both intervals compared."
    else:
        reproduced_inside = True
        overlap = reported_inside
        detail = (
            "One-sided check: the original reported no interval, so only "
            "containment of the reported point was tested."
        )

    if reported_inside and reproduced_inside:
        outcome = ReproductionOutcome.REPRODUCED
    elif overlap:
        outcome = ReproductionOutcome.PARTIALLY_REPRODUCED
    else:
        outcome = ReproductionOutcome.NOT_REPRODUCED

    return EraResult(
        outcome=outcome,
        reported=reported_value,
        reproduced=reproduced_value,
        deviation=deviation,
        detail=detail,
    )

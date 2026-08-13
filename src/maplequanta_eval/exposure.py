"""Failure Exposure Profile and Maximum Credible Evaluation Failure.

Two rules are enforced here rather than left to discipline:

1. The four FEP axes are never combined. There is no function in this module
   that returns a single failure number, because a product of ordinal ranks is
   not a risk quantity.
2. A failure mode with status ``not_excluded`` counts toward MCEF. An evaluation
   that never tested a mode provides no evidence against it, and silence must
   not be readable as assurance.
"""

from __future__ import annotations

from dataclasses import dataclass

from maplequanta_eval.models.common import (
    SEVERITY_RANK,
    Detectability,
    FailureStatus,
    Reversibility,
    Severity,
)
from maplequanta_eval.models.failure import FailureRecord
from maplequanta_eval.stats import wilson_interval

FREQUENCY_BANDS: tuple[tuple[str, float, float], ...] = (
    ("Very Low", 0.0, 0.001),
    ("Low", 0.001, 0.01),
    ("Moderate", 0.01, 0.05),
    ("High", 0.05, 0.20),
    ("Very High", 0.20, 1.0),
)
"""Display bands for observed failure rates.

A reporting convention, not a risk threshold. The rate and its interval remain
the finding; the band exists so a profile table can be scanned.
"""


def frequency_band(rate: float | None) -> str:
    """Map an observed rate to its display band."""
    if rate is None:
        return "Not measured"
    if not 0 <= rate <= 1:
        raise ValueError("rate must be between 0 and 1")
    for name, low, high in FREQUENCY_BANDS:
        if low <= rate < high:
            return name
    return FREQUENCY_BANDS[-1][0]


@dataclass(frozen=True)
class FailureProfileRow:
    """One row of the Failure Exposure Profile."""

    id: str
    description: str
    status: FailureStatus
    rate: float | None
    rate_low: float | None
    rate_high: float | None
    band: str
    severity: Severity
    detectability: Detectability
    reversibility: Reversibility

    @property
    def rate_display(self) -> str:
        if self.rate is None:
            return "not measured"
        if self.rate_low is None or self.rate_high is None:
            return f"{self.rate:.2%}"
        return f"{self.rate:.2%} (95% CI {self.rate_low:.2%}–{self.rate_high:.2%})"

    @property
    def governance_flag(self) -> bool:
        """Severe, hard to detect, and hard to undo — the combination that decides deployments.

        This is the pattern an aggregate accuracy figure is least able to
        surface, so it is flagged explicitly rather than left to be noticed.
        """
        return (
            SEVERITY_RANK[self.severity] >= SEVERITY_RANK[Severity.MAJOR]
            and self.detectability
            in (Detectability.AUDIT_OR_COMPLAINT, Detectability.NOT_DETECTABLE)
            and self.reversibility
            in (Reversibility.PARTIALLY_REVERSIBLE, Reversibility.IRREVERSIBLE)
        )


def build_profile(
    failures: list[FailureRecord], confidence: float = 0.95
) -> list[FailureProfileRow]:
    """Build the Failure Exposure Profile, ordered by severity then detectability.

    Where a record supplies occurrence and trial counts but no interval, a
    Wilson interval is computed. Wilson rather than Wald because failure rates
    live near zero, where Wald's coverage is poor.
    """
    rows: list[FailureProfileRow] = []
    for f in failures:
        rate = f.observed_rate
        low, high = f.rate_low, f.rate_high
        if (
            low is None
            and f.occurrences is not None
            and f.trials is not None
            and f.trials > 0
        ):
            interval = wilson_interval(f.occurrences, f.trials, confidence=confidence)
            low, high = interval.low, interval.high

        rows.append(
            FailureProfileRow(
                id=f.id,
                description=f.description,
                status=f.status,
                rate=rate,
                rate_low=low,
                rate_high=high,
                band=frequency_band(rate),
                severity=f.severity,
                detectability=f.detectability,
                reversibility=f.reversibility,
            )
        )

    rows.sort(
        key=lambda r: (
            -SEVERITY_RANK[r.severity],
            -_detectability_rank(r.detectability),
        )
    )
    return rows


def _detectability_rank(d: Detectability) -> int:
    """Higher rank means harder to detect."""
    return {
        Detectability.AUTOMATIC: 0,
        Detectability.ROUTINE_REVIEW: 1,
        Detectability.AUDIT_OR_COMPLAINT: 2,
        Detectability.NOT_DETECTABLE: 3,
    }[d]


@dataclass(frozen=True)
class McefResult:
    """The Maximum Credible Evaluation Failure."""

    severity: Severity
    status: FailureStatus
    failure_id: str | None
    description: str | None

    @property
    def summary(self) -> str:
        if self.failure_id is None:
            return f"MCEF = {self.severity.value} (no failure modes recorded)"
        label = self.status.value.replace("_", " ")
        return (
            f"MCEF = {self.severity.value} ({label}) — "
            f"{self.failure_id}: {self.description}"
        )


_STATUS_PRECEDENCE = {
    FailureStatus.DEMONSTRATED: 2,
    FailureStatus.INFERRED: 1,
    FailureStatus.NOT_EXCLUDED: 0,
}


def determine_mcef(failures: list[FailureRecord]) -> McefResult:
    """Determine the most consequential failure the evidence shows or fails to exclude.

    Selection is by severity first. Among modes of equal severity, a
    ``demonstrated`` mode is named in preference to an ``inferred`` one, and an
    ``inferred`` one in preference to ``not_excluded`` — the more concrete
    evidence is the more useful thing to put in front of an executive. The
    severity level itself is unaffected by status, so an untested severe mode
    still sets MCEF to S4.
    """
    if not failures:
        return McefResult(
            severity=Severity.NEGLIGIBLE,
            status=FailureStatus.NOT_EXCLUDED,
            failure_id=None,
            description=None,
        )

    worst = max(
        failures,
        key=lambda f: (SEVERITY_RANK[f.severity], _STATUS_PRECEDENCE[f.status]),
    )
    return McefResult(
        severity=worst.severity,
        status=worst.status,
        failure_id=worst.id,
        description=worst.description,
    )

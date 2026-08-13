"""Failure records on the four Failure Exposure Profile axes.

The axes are never combined into a single number. ``Severity``,
``Detectability``, and ``Reversibility`` are ordinal codes; multiplying or
summing ordinal codes does not produce a risk quantity.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from maplequanta_eval.models.common import (
    Detectability,
    FailureStatus,
    Reversibility,
    Severity,
)


class FailureRecord(BaseModel):
    """One observed or inferred failure mode."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^FR-[A-Z0-9-]+$")
    description: str = Field(min_length=1)
    status: FailureStatus = FailureStatus.DEMONSTRATED

    occurrences: int | None = Field(
        default=None, ge=0, description="Observed occurrences. Null when not measured."
    )
    trials: int | None = Field(
        default=None, ge=1, description="Trials in which the mode could have occurred."
    )
    rate_low: float | None = Field(default=None, ge=0, le=1)
    rate_high: float | None = Field(default=None, ge=0, le=1)

    severity: Severity
    detectability: Detectability
    reversibility: Reversibility

    recovery_behaviour: str | None = Field(
        default=None,
        description="Did the system detect its own failure, escalate, or proceed confidently?",
    )
    conditions: list[str] = Field(
        default_factory=list, description="Stress conditions under which it appeared."
    )
    operational_implication: str | None = None
    related_claims: list[str] = Field(default_factory=list)
    related_evaluations: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_counts(self) -> FailureRecord:
        if (
            self.occurrences is not None
            and self.trials is not None
            and self.occurrences > self.trials
        ):
            raise ValueError("occurrences cannot exceed trials")
        if self.status is FailureStatus.NOT_EXCLUDED and self.occurrences:
            raise ValueError(
                "status 'not_excluded' means the mode was not observed; "
                "occurrences must be 0 or null"
            )
        if (self.rate_low is None) != (self.rate_high is None):
            raise ValueError("rate_low and rate_high must be provided together")
        if (
            self.rate_low is not None
            and self.rate_high is not None
            and self.rate_low > self.rate_high
        ):
            raise ValueError("rate_low must not exceed rate_high")
        return self

    @property
    def observed_rate(self) -> float | None:
        """Point estimate of the failure rate, or None when not measured."""
        if self.occurrences is None or self.trials is None or self.trials == 0:
            return None
        return self.occurrences / self.trials

"""Production Evaluation Gap.

PEG measures how much of a reported figure survives the constraints under which
the system will actually run.

The module's most important behaviour is refusal. Two numbers that do not
measure the same thing must not be subtracted, so :func:`compute_peg` checks
five commensurability preconditions and returns a *non-computable* result with a
stated reason when any of them fails. A gap figure that quietly compared an
English laboratory result with a bilingual production result would look exactly
like a finding and would not be one.
"""

from __future__ import annotations

from dataclasses import dataclass

from maplequanta_eval.models.record import EvaluationRecord, MetricResult
from maplequanta_eval.stats import Interval, paired_difference_interval


@dataclass(frozen=True)
class PegResult:
    """The outcome of a PEG computation, computable or not."""

    computable: bool
    metric: str
    laboratory: float | None = None
    production: float | None = None
    gap: float | None = None
    unit: str | None = None
    interval: Interval | None = None
    reason: str | None = None
    relative_gap: float | None = None
    warnings: tuple[str, ...] = ()

    @property
    def summary(self) -> str:
        if not self.computable:
            return f"PEG not computable for '{self.metric}' — {self.reason}"
        unit = f" {self.unit}" if self.unit else ""
        base = (
            f"{self.laboratory}{unit} → {self.production}{unit} "
            f"(PEG = {self.gap:.4g}{unit}"
        )
        if self.interval is not None:
            base += (
                f", {self.interval.confidence:.0%} CI "
                f"[{self.interval.low:.4g}, {self.interval.high:.4g}]"
            )
        return base + ")"


def check_commensurability(
    laboratory: EvaluationRecord,
    production: EvaluationRecord,
    metric_name: str,
) -> list[str]:
    """Return the reasons, if any, that the two records cannot be compared.

    The five preconditions from ``methodology/metrics.md`` §2: same construct
    (metric name and stated population), same metric direction and unit, same
    item set, same system version, and conditions differing only in the
    production constraints under study.
    """
    problems: list[str] = []

    lab_metric = laboratory.metric(metric_name)
    prod_metric = production.metric(metric_name)

    if lab_metric is None:
        problems.append(f"metric '{metric_name}' absent from the laboratory record")
    if prod_metric is None:
        problems.append(f"metric '{metric_name}' absent from the production record")
    if lab_metric is None or prod_metric is None:
        return problems

    if lab_metric.direction != prod_metric.direction:
        problems.append("metric direction differs between records")
    if lab_metric.unit != prod_metric.unit:
        problems.append(
            f"units differ ({lab_metric.unit!r} vs {prod_metric.unit!r})"
        )
    if lab_metric.population != prod_metric.population:
        problems.append(
            f"populations differ ({lab_metric.population!r} vs {prod_metric.population!r})"
        )
    if (
        lab_metric.n_items is not None
        and prod_metric.n_items is not None
        and lab_metric.n_items != prod_metric.n_items
    ):
        problems.append(
            f"item counts differ ({lab_metric.n_items} vs {prod_metric.n_items})"
        )
    if laboratory.system.version != production.system.version:
        problems.append(
            f"system versions differ ({laboratory.system.version!r} vs "
            f"{production.system.version!r})"
        )
    if laboratory.environment.production_constrained:
        problems.append("the laboratory record is itself marked production_constrained")
    if not production.environment.production_constrained:
        problems.append("the production record is not marked production_constrained")

    return problems


def _directed_gap(lab: MetricResult, prod: MetricResult) -> float:
    """Gap oriented so that positive always means production is worse."""
    if lab.direction.value == "higher_is_better":
        return lab.value - prod.value
    return prod.value - lab.value


def compute_peg(
    laboratory: EvaluationRecord,
    production: EvaluationRecord,
    metric_name: str,
    paired_deltas: list[float] | None = None,
    confidence: float = 0.95,
    tolerance: float | None = None,
) -> PegResult:
    """Compute the Production Evaluation Gap for one metric.

    Args:
        laboratory: the unconstrained evaluation record.
        production: the production-constrained evaluation record.
        metric_name: the metric to compare; must be present in both.
        paired_deltas: per-item differences, oriented so that positive means
            production is worse. Supplied when the same items were measured
            under both conditions, which is what makes an interval available.
        confidence: interval confidence level.
        tolerance: how far the mean of the paired deltas may sit from the
            aggregate gap before a reconciliation warning is raised. Defaults
            to 1% of the gap, or 1e-9 where the gap is near zero — reported
            figures are normally rounded, so an exact match is not expected,
            but a material discrepancy means the deltas do not belong to these
            figures.

    Returns:
        A :class:`PegResult`. When commensurability fails, ``computable`` is
        False and ``reason`` states why — this is a finding, not an error.
    """
    problems = check_commensurability(laboratory, production, metric_name)
    if problems:
        return PegResult(
            computable=False,
            metric=metric_name,
            reason="; ".join(problems),
        )

    lab = laboratory.metric(metric_name)
    prod = production.metric(metric_name)
    assert lab is not None and prod is not None  # guaranteed by the check above

    gap = _directed_gap(lab, prod)

    interval: Interval | None = None
    warnings: list[str] = []
    if paired_deltas:
        interval = paired_difference_interval(paired_deltas, confidence=confidence)
        warnings.extend(interval.warnings)
        limit = tolerance if tolerance is not None else max(1e-9, 0.01 * abs(gap))
        if abs(interval.point - gap) > limit:
            warnings.append(
                f"mean of paired deltas ({interval.point:.4g}) differs from the "
                f"aggregate gap ({gap:.4g}) by more than {limit:.3g}; check that "
                "the deltas belong to these figures"
            )
    else:
        warnings.append(
            "no paired per-item differences supplied; the gap is reported "
            "without an interval and cannot support a comparison"
        )

    relative: float | None = None
    if lab.value not in (0, None):
        relative = gap / abs(lab.value)

    return PegResult(
        computable=True,
        metric=metric_name,
        laboratory=lab.value,
        production=prod.value,
        gap=gap,
        unit=lab.unit,
        interval=interval,
        relative_gap=relative,
        warnings=tuple(warnings),
    )


@dataclass(frozen=True)
class ConstraintEffect:
    """The observed effect of one production constraint applied alone."""

    constraint: str
    value: float
    effect: float


def attribute_constraints(
    baseline: float,
    single_constraint_values: dict[str, float],
    higher_is_better: bool = True,
) -> tuple[list[ConstraintEffect], str]:
    """Decompose a gap by constraint, applying each one individually.

    Args:
        baseline: the unconstrained laboratory figure.
        single_constraint_values: metric value with each constraint applied alone.
        higher_is_better: metric direction.

    Returns:
        The per-constraint effects, ordered largest first, and a caveat string
        that must accompany them in any report.

    Note:
        Constraint effects are **not additive**. The individual effects will
        generally not sum to the full PEG because constraints interact. This
        decomposition is diagnostic — it identifies which control is responsible
        for the loss — and the full-constraint measurement remains the reported
        figure.
    """
    effects = [
        ConstraintEffect(
            constraint=name,
            value=value,
            effect=(baseline - value) if higher_is_better else (value - baseline),
        )
        for name, value in single_constraint_values.items()
    ]
    effects.sort(key=lambda e: e.effect, reverse=True)
    caveat = (
        "Constraint effects are diagnostic and not additive; they will not sum "
        "to the full PEG because constraints interact."
    )
    return effects, caveat

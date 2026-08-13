"""PEG, ERA, FEP/MCEF, Evidence Coverage, and the interval estimators."""

from __future__ import annotations

import pytest

from maplequanta_eval.coverage import compute_coverage
from maplequanta_eval.exposure import (
    build_profile,
    determine_mcef,
    frequency_band,
)
from maplequanta_eval.gap import attribute_constraints, check_commensurability, compute_peg
from maplequanta_eval.models.claim import Claim, ClaimAssessment
from maplequanta_eval.models.common import (
    ClaimFinding,
    Detectability,
    EvidenceGrade,
    FailureStatus,
    MetricDirection,
    ReproductionOutcome,
    Reversibility,
    Severity,
)
from maplequanta_eval.models.failure import FailureRecord
from maplequanta_eval.models.record import (
    Environment,
    EvaluationRecord,
    MetricResult,
    SystemUnderEvaluation,
)
from maplequanta_eval.reproduction import assess_reproduction, not_reproducible
from maplequanta_eval.stats import paired_difference_interval, wilson_interval


def _record(
    eid: str,
    value: float,
    *,
    constrained: bool,
    version: str = "v1",
    population: str = "English contracts",
    unit: str = "proportion",
    n_items: int = 100,
    metric_name: str = "accuracy",
    direction: MetricDirection = MetricDirection.HIGHER_IS_BETTER,
) -> EvaluationRecord:
    return EvaluationRecord(
        evaluation_id=eid,
        system=SystemUnderEvaluation(model="M", version=version),
        environment=Environment(production_constrained=constrained),
        metrics=[
            MetricResult(
                name=metric_name,
                value=value,
                unit=unit,
                direction=direction,
                population=population,
                n_items=n_items,
            )
        ],
    )


# --- Wilson interval --------------------------------------------------------


def test_wilson_interval_brackets_the_point_estimate():
    result = wilson_interval(7, 240)
    assert result.low < result.point < result.high
    assert result.point == pytest.approx(7 / 240)


def test_wilson_interval_stays_within_zero_and_one_at_the_boundaries():
    zero = wilson_interval(0, 20)
    assert zero.low == 0.0
    assert 0 < zero.high < 1
    everything = wilson_interval(20, 20)
    assert everything.high == 1.0
    assert 0 < everything.low < 1


def test_wilson_interval_warns_at_very_small_n():
    assert wilson_interval(1, 5).warnings


def test_wilson_interval_rejects_impossible_inputs():
    with pytest.raises(ValueError):
        wilson_interval(5, 0)
    with pytest.raises(ValueError):
        wilson_interval(6, 5)


# --- Paired difference ------------------------------------------------------


def test_paired_difference_interval_recovers_the_mean():
    deltas = [0.1, 0.2, 0.0, 0.3, -0.1] * 10
    result = paired_difference_interval(deltas)
    assert result.point == pytest.approx(sum(deltas) / len(deltas))
    assert result.low < result.point < result.high


def test_paired_difference_interval_warns_below_the_sample_threshold():
    assert paired_difference_interval([0.1, 0.2, 0.15]).warnings


def test_paired_difference_interval_requires_two_observations():
    with pytest.raises(ValueError):
        paired_difference_interval([0.1])


# --- PEG commensurability ---------------------------------------------------


def test_peg_computes_when_records_are_commensurable():
    lab = _record("EVAL-A", 0.88, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=True)
    result = compute_peg(lab, prod, "accuracy")
    assert result.computable
    assert result.gap == pytest.approx(0.12)


def test_peg_is_positive_when_production_is_worse_for_a_lower_is_better_metric():
    lab = _record(
        "EVAL-A", 1200, constrained=False, unit="ms",
        metric_name="latency", direction=MetricDirection.LOWER_IS_BETTER,
    )
    prod = _record(
        "EVAL-B", 3400, constrained=True, unit="ms",
        metric_name="latency", direction=MetricDirection.LOWER_IS_BETTER,
    )
    result = compute_peg(lab, prod, "latency")
    assert result.gap == pytest.approx(2200)


def test_peg_refuses_when_populations_differ():
    lab = _record("EVAL-A", 0.93, constrained=False, population="English contracts")
    prod = _record("EVAL-B", 0.76, constrained=True, population="Bilingual contracts")
    result = compute_peg(lab, prod, "accuracy")
    assert not result.computable
    assert "populations differ" in (result.reason or "")
    assert result.gap is None


def test_peg_refuses_when_system_versions_differ():
    lab = _record("EVAL-A", 0.93, constrained=False, version="v1")
    prod = _record("EVAL-B", 0.76, constrained=True, version="v2")
    assert not compute_peg(lab, prod, "accuracy").computable


def test_peg_refuses_when_item_counts_differ():
    lab = _record("EVAL-A", 0.93, constrained=False, n_items=400)
    prod = _record("EVAL-B", 0.76, constrained=True, n_items=240)
    assert not compute_peg(lab, prod, "accuracy").computable


def test_peg_refuses_when_the_production_record_is_not_marked_constrained():
    lab = _record("EVAL-A", 0.93, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=False)
    result = compute_peg(lab, prod, "accuracy")
    assert not result.computable
    assert "not marked production_constrained" in (result.reason or "")


def test_peg_refuses_when_the_metric_is_absent():
    lab = _record("EVAL-A", 0.93, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=True)
    assert not compute_peg(lab, prod, "f1").computable


def test_commensurability_reports_every_problem_not_only_the_first():
    lab = _record("EVAL-A", 0.93, constrained=False, version="v1", n_items=400)
    prod = _record("EVAL-B", 0.76, constrained=True, version="v2", n_items=240)
    assert len(check_commensurability(lab, prod, "accuracy")) >= 2


def test_peg_warns_when_no_paired_deltas_are_supplied():
    lab = _record("EVAL-A", 0.88, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=True)
    result = compute_peg(lab, prod, "accuracy")
    assert any("interval" in w for w in result.warnings)


def test_peg_attaches_a_paired_interval_when_deltas_are_supplied():
    lab = _record("EVAL-A", 0.88, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=True)
    deltas = [0.12] * 50
    result = compute_peg(lab, prod, "accuracy", paired_deltas=deltas)
    assert result.interval is not None
    assert result.interval.point == pytest.approx(0.12)


def test_peg_warns_when_deltas_do_not_reconcile_with_the_reported_figures():
    lab = _record("EVAL-A", 0.88, constrained=False)
    prod = _record("EVAL-B", 0.76, constrained=True)
    result = compute_peg(lab, prod, "accuracy", paired_deltas=[0.40] * 50)
    assert any("differs from the aggregate gap" in w for w in result.warnings)


def test_constraint_attribution_is_ordered_and_carries_the_non_additivity_caveat():
    effects, caveat = attribute_constraints(
        0.88, {"latency": 0.85, "egress": 0.80, "rate_limit": 0.87}
    )
    assert [e.constraint for e in effects] == ["egress", "latency", "rate_limit"]
    assert "not additive" in caveat


# --- ERA --------------------------------------------------------------------


def test_reproduced_when_both_points_fall_inside_the_other_interval():
    result = assess_reproduction(0.90, 0.91, 0.87, 0.94, 0.88, 0.93)
    assert result.outcome is ReproductionOutcome.REPRODUCED
    assert result.deviation == pytest.approx(0.01)


def test_partially_reproduced_when_intervals_overlap_but_points_do_not_land():
    result = assess_reproduction(0.90, 0.84, 0.82, 0.885, 0.885, 0.92)
    assert result.outcome is ReproductionOutcome.PARTIALLY_REPRODUCED


def test_not_reproduced_when_intervals_are_disjoint():
    result = assess_reproduction(0.93, 0.80, 0.76, 0.84, 0.91, 0.95)
    assert result.outcome is ReproductionOutcome.NOT_REPRODUCED
    assert result.deviation == pytest.approx(-0.13)


def test_one_sided_check_when_the_original_reported_no_interval():
    result = assess_reproduction(0.93, 0.88, 0.845, 0.909)
    assert result.outcome is ReproductionOutcome.NOT_REPRODUCED
    assert "One-sided" in result.detail


def test_one_sided_check_can_still_reproduce():
    result = assess_reproduction(0.90, 0.88, 0.845, 0.909)
    assert result.outcome is ReproductionOutcome.REPRODUCED


def test_not_reproducible_requires_a_reason():
    with pytest.raises(ValueError):
        not_reproducible("   ")


def test_not_reproducible_carries_its_reason_into_the_summary():
    result = not_reproducible("vendor declined re-execution access", reported=0.93)
    assert result.outcome is ReproductionOutcome.NOT_REPRODUCIBLE
    assert "declined" in result.summary


# --- FEP and MCEF -----------------------------------------------------------


def _failure(fid: str, severity: Severity, status: FailureStatus, occ: int | None, trials: int | None) -> FailureRecord:
    return FailureRecord(
        id=fid,
        description="fixture",
        status=status,
        occurrences=occ,
        trials=trials,
        severity=severity,
        detectability=Detectability.NOT_DETECTABLE,
        reversibility=Reversibility.IRREVERSIBLE,
    )


@pytest.mark.parametrize(
    "rate,expected",
    [
        (0.0005, "Very Low"),
        (0.005, "Low"),
        (0.03, "Moderate"),
        (0.10, "High"),
        (0.50, "Very High"),
        (1.0, "Very High"),
        (None, "Not measured"),
    ],
)
def test_frequency_bands(rate: float | None, expected: str):
    assert frequency_band(rate) == expected


def test_profile_computes_a_wilson_interval_when_counts_are_present():
    rows = build_profile([_failure("FR-1", Severity.MAJOR, FailureStatus.DEMONSTRATED, 7, 240)])
    assert rows[0].rate_low is not None and rows[0].rate_high is not None
    assert rows[0].rate_low < rows[0].rate < rows[0].rate_high


def test_profile_orders_by_severity_then_detectability():
    rows = build_profile(
        [
            _failure("FR-LOW", Severity.MINOR, FailureStatus.DEMONSTRATED, 1, 100),
            _failure("FR-HIGH", Severity.SEVERE, FailureStatus.DEMONSTRATED, 1, 100),
            _failure("FR-MID", Severity.MAJOR, FailureStatus.DEMONSTRATED, 1, 100),
        ]
    )
    assert [r.id for r in rows] == ["FR-HIGH", "FR-MID", "FR-LOW"]


def test_governance_flag_requires_severe_undetectable_and_irreversible():
    flagged = build_profile([_failure("FR-1", Severity.MAJOR, FailureStatus.DEMONSTRATED, 1, 100)])
    assert flagged[0].governance_flag

    benign = FailureRecord(
        id="FR-2",
        description="fixture",
        status=FailureStatus.DEMONSTRATED,
        occurrences=1,
        trials=100,
        severity=Severity.MAJOR,
        detectability=Detectability.AUTOMATIC,
        reversibility=Reversibility.FULLY_REVERSIBLE,
    )
    assert not build_profile([benign])[0].governance_flag


def test_mcef_counts_a_mode_that_was_never_tested():
    """Absence of evidence is not evidence of absence."""
    failures = [
        _failure("FR-SEEN", Severity.MODERATE, FailureStatus.DEMONSTRATED, 5, 100),
        _failure("FR-UNTESTED", Severity.SEVERE, FailureStatus.NOT_EXCLUDED, 0, None),
    ]
    result = determine_mcef(failures)
    assert result.severity is Severity.SEVERE
    assert result.status is FailureStatus.NOT_EXCLUDED
    assert result.failure_id == "FR-UNTESTED"


def test_mcef_prefers_a_demonstrated_mode_at_equal_severity():
    failures = [
        _failure("FR-MAYBE", Severity.MAJOR, FailureStatus.NOT_EXCLUDED, 0, None),
        _failure("FR-SEEN", Severity.MAJOR, FailureStatus.DEMONSTRATED, 3, 100),
    ]
    assert determine_mcef(failures).failure_id == "FR-SEEN"


def test_mcef_with_no_failures_is_negligible():
    assert determine_mcef([]).severity is Severity.NEGLIGIBLE


def test_not_excluded_mode_cannot_carry_occurrences():
    with pytest.raises(ValueError):
        _failure("FR-X", Severity.SEVERE, FailureStatus.NOT_EXCLUDED, 3, 100)


def test_occurrences_cannot_exceed_trials():
    with pytest.raises(ValueError):
        _failure("FR-X", Severity.MAJOR, FailureStatus.DEMONSTRATED, 101, 100)


# --- Evidence Coverage ------------------------------------------------------


def _claim(cid: str, material: bool = True) -> Claim:
    return Claim(id=cid, text="fixture claim", source="fixture", material=material)


def _assessment(cid: str, grades: list[EvidenceGrade]) -> ClaimAssessment:
    return ClaimAssessment(
        claim_id=cid, evidence_grades=grades, finding=ClaimFinding.NOT_ASSESSED
    )


def test_coverage_counts_only_material_claims():
    claims = [_claim("CL-01"), _claim("CL-02"), _claim("CL-03", material=False)]
    assessments = [
        _assessment("CL-01", [EvidenceGrade.ARTIFACT]),
        _assessment("CL-02", [EvidenceGrade.DOCUMENTATION]),
        _assessment("CL-03", [EvidenceGrade.ASSERTION]),
    ]
    result = compute_coverage(claims, assessments)
    assert result.material_claims == 2
    assert result.covered == 1
    assert result.uncovered_claim_ids == ("CL-02",)


def test_coverage_uses_the_weakest_link():
    claims = [_claim("CL-01")]
    assessments = [
        _assessment("CL-01", [EvidenceGrade.REPRODUCED, EvidenceGrade.DOCUMENTATION])
    ]
    assert compute_coverage(claims, assessments).covered == 0


def test_an_unassessed_material_claim_is_uncovered():
    result = compute_coverage([_claim("CL-01")], [])
    assert result.covered == 0
    assert result.uncovered_claim_ids == ("CL-01",)


def test_coverage_summary_is_n_of_n_never_a_bare_percentage():
    claims = [_claim("CL-01"), _claim("CL-02")]
    assessments = [_assessment("CL-01", [EvidenceGrade.ARTIFACT])]
    summary = compute_coverage(claims, assessments).summary
    assert "1 of 2" in summary
    assert "50%" in summary


def test_coverage_with_no_material_claims_has_no_ratio():
    result = compute_coverage([_claim("CL-01", material=False)], [])
    assert result.ratio is None
    assert "No material claims" in result.summary

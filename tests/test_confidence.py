"""The ECL floor rule.

Each test knocks out exactly one precondition and asserts where the ladder
stops. Together they document every gate in ``confidence.py``.
"""

from __future__ import annotations

import pytest
from conftest import all_dimensions, perfect_assessment

from maplequanta_eval.confidence import apply_confidence, derive_confidence
from maplequanta_eval.models.claim import DimensionAssessment
from maplequanta_eval.models.common import (
    ConfidenceLevel,
    Dimension,
    DimensionRating,
    EvidenceGrade,
    IndependencePosition,
)


def _with_dimension(
    rating: DimensionRating, dimension: Dimension
) -> list[DimensionAssessment]:
    dims = all_dimensions()
    return [
        DimensionAssessment(
            dimension=d.dimension,
            rating=rating if d.dimension is dimension else d.rating,
            evidence_grade=d.evidence_grade,
            key_finding=d.key_finding,
            critical_concern_reason=(
                "fixture" if rating is DimensionRating.CRITICAL_CONCERN and d.dimension is dimension else None
            ),
        )
        for d in dims
    ]


def test_perfect_assessment_reaches_c4():
    assert derive_confidence(perfect_assessment()).level is ConfidenceLevel.ROBUSTLY_VERIFIED


def test_ladder_is_monotone_and_records_satisfied_levels():
    result = derive_confidence(perfect_assessment())
    assert result.blocked_at is None
    assert result.blockers == ()
    assert len(result.satisfied) == 4


# --- C1 gates ---------------------------------------------------------------


def test_no_evidence_above_assertion_gives_c0():
    a = perfect_assessment(evidence_grades=[EvidenceGrade.ASSERTION])
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.UNSUBSTANTIATED
    assert any("E0" in b for b in result.blockers)


def test_unidentified_version_gives_c0():
    result = derive_confidence(perfect_assessment(system_version_identified=False))
    assert result.level is ConfidenceLevel.UNSUBSTANTIATED
    assert any("version" in b for b in result.blockers)


def test_critical_concern_on_d1_caps_at_c0():
    a = perfect_assessment(
        dimensions=_with_dimension(
            DimensionRating.CRITICAL_CONCERN, Dimension.CONSTRUCT_VALIDITY
        )
    )
    assert derive_confidence(a).level is ConfidenceLevel.UNSUBSTANTIATED


def test_critical_concern_on_d2_caps_at_c0():
    a = perfect_assessment(
        dimensions=_with_dimension(
            DimensionRating.CRITICAL_CONCERN, Dimension.EVIDENCE_INTEGRITY
        )
    )
    assert derive_confidence(a).level is ConfidenceLevel.UNSUBSTANTIATED


def test_critical_concern_elsewhere_caps_at_c1():
    """A Critical Concern outside D1/D2 caps at C1, not C0."""
    a = perfect_assessment(
        dimensions=_with_dimension(
            DimensionRating.CRITICAL_CONCERN, Dimension.ENVIRONMENT_INTEGRITY
        )
    )
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.INDICATIVE
    assert any("Critical Concern" in b for b in result.blockers)


# --- C2 gates ---------------------------------------------------------------


def test_documentation_only_caps_at_c1():
    a = perfect_assessment(evidence_grades=[EvidenceGrade.DOCUMENTATION])
    assert derive_confidence(a).level is ConfidenceLevel.INDICATIVE


def test_uncharacterised_uncertainty_caps_at_c1():
    a = perfect_assessment(uncertainty_characterised=False)
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.INDICATIVE
    assert any("uncertainty" in b for b in result.blockers)


def test_single_trial_on_stochastic_system_caps_at_c1():
    a = perfect_assessment(trials_per_item=1, stochastic_system=True)
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.INDICATIVE
    assert any("trials" in b for b in result.blockers)


def test_single_trial_is_acceptable_on_a_deterministic_system():
    a = perfect_assessment(trials_per_item=1, stochastic_system=False)
    assert derive_confidence(a).level is ConfidenceLevel.ROBUSTLY_VERIFIED


# --- C3 gates ---------------------------------------------------------------


def test_artifact_evidence_caps_at_c2():
    a = perfect_assessment(evidence_grades=[EvidenceGrade.ARTIFACT])
    assert derive_confidence(a).level is ConfidenceLevel.SUPPORTED


def test_self_evaluation_caps_at_c2():
    a = perfect_assessment(independence=IndependencePosition.SELF_EVALUATION)
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.SUPPORTED
    assert any("independence" in b for b in result.blockers)


def test_failed_reproduction_caps_at_c2():
    a = perfect_assessment(reproduction_agreed=False)
    assert derive_confidence(a).level is ConfidenceLevel.SUPPORTED


def test_unassessed_production_realism_caps_at_c2():
    a = perfect_assessment(production_realism_assessed=False)
    assert derive_confidence(a).level is ConfidenceLevel.SUPPORTED


# --- C4 gates ---------------------------------------------------------------


@pytest.mark.parametrize(
    "field",
    [
        "production_constrained_execution",
        "peg_resolved",
        "failure_characterisation_complete",
        "mcef_stated",
        "sealed_material_used",
    ],
)
def test_each_c4_precondition_caps_at_c3(field: str):
    a = perfect_assessment(**{field: False})
    assert derive_confidence(a).level is ConfidenceLevel.INDEPENDENTLY_VERIFIED


def test_reproduced_but_not_adversarially_validated_caps_at_c3():
    a = perfect_assessment(evidence_grades=[EvidenceGrade.REPRODUCED])
    assert derive_confidence(a).level is ConfidenceLevel.INDEPENDENTLY_VERIFIED


def test_one_dimension_below_adequate_caps_at_c3():
    a = perfect_assessment(
        dimensions=_with_dimension(DimensionRating.LIMITED, Dimension.PRODUCTION_REALISM)
    )
    result = derive_confidence(a)
    assert result.level is ConfidenceLevel.INDEPENDENTLY_VERIFIED
    assert any("D4" in b for b in result.blockers)


def test_missing_dimension_assessment_caps_at_c3():
    """An unassessed dimension is not treated as a pass."""
    dims = [d for d in all_dimensions() if d.dimension is not Dimension.ENVIRONMENT_INTEGRITY]
    a = perfect_assessment(dimensions=dims)
    assert derive_confidence(a).level is ConfidenceLevel.INDEPENDENTLY_VERIFIED


# --- Weakest link -----------------------------------------------------------


def test_weakest_link_governs_not_the_average():
    """An E4 finding resting on an E0 element is an E0 finding."""
    a = perfect_assessment(
        evidence_grades=[
            EvidenceGrade.ADVERSARIALLY_VALIDATED,
            EvidenceGrade.ADVERSARIALLY_VALIDATED,
            EvidenceGrade.ASSERTION,
        ]
    )
    result = derive_confidence(a)
    assert result.governing_grade is EvidenceGrade.ASSERTION
    assert result.level is ConfidenceLevel.UNSUBSTANTIATED


def test_empty_evidence_is_treated_as_assertion():
    a = perfect_assessment(evidence_grades=[])
    result = derive_confidence(a)
    assert result.governing_grade is EvidenceGrade.ASSERTION
    assert result.level is ConfidenceLevel.UNSUBSTANTIATED


# --- Determinism and application -------------------------------------------


def test_derivation_is_deterministic():
    a = perfect_assessment()
    assert derive_confidence(a) == derive_confidence(a)


def test_apply_confidence_writes_level_and_rationale_without_mutating():
    a = perfect_assessment()
    updated = apply_confidence(a)
    assert a.confidence is None
    assert updated.confidence is ConfidenceLevel.ROBUSTLY_VERIFIED
    assert updated.confidence_rationale

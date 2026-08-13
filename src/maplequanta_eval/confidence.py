"""Derivation of the Evaluation Confidence Level.

The ECL is a *floor rule*, not a score: it is the highest level for which every
precondition of that level and of all levels below it is satisfied. Failing a
precondition does not subtract points — it caps the level.

This module is the reason MQ-EVA conclusions are auditable. Anyone holding a
``ClaimAssessment`` can recompute its ECL and see precisely which precondition
stopped it going higher. There is no hidden weighting and no assessor judgement
applied silently between the inputs and the conclusion.

Preconditions are specified in ``methodology/metrics.md`` §1.
"""

from __future__ import annotations

from dataclasses import dataclass

from maplequanta_eval.models.claim import ClaimAssessment
from maplequanta_eval.models.common import (
    ConfidenceLevel,
    Dimension,
    DimensionRating,
    EvidenceGrade,
    IndependencePosition,
    grade_at_least,
    independence_at_least,
    rating_at_least,
    weakest_grade,
)

_ALL_DIMENSIONS = list(Dimension)


@dataclass(frozen=True)
class ConfidenceResult:
    """A derived ECL together with the reasoning that produced it."""

    level: ConfidenceLevel
    governing_grade: EvidenceGrade
    satisfied: tuple[str, ...]
    blocked_at: ConfidenceLevel | None
    blockers: tuple[str, ...]

    @property
    def rationale(self) -> list[str]:
        lines = [f"Governing evidence grade (weakest link): {self.governing_grade.value}."]
        lines.extend(self.satisfied)
        if self.blocked_at is not None:
            lines.append(
                f"Capped below {self.blocked_at.value} by: " + "; ".join(self.blockers) + "."
            )
        return lines


def _c1_blockers(a: ClaimAssessment, governing: EvidenceGrade) -> list[str]:
    blockers: list[str] = []
    if not grade_at_least(governing, EvidenceGrade.DOCUMENTATION):
        blockers.append("no evidence above E0 Assertion")
    if not a.system_version_identified:
        blockers.append("exact system version not identified")

    d1 = a.rating_for(Dimension.CONSTRUCT_VALIDITY)
    if d1 is None or not rating_at_least(d1, DimensionRating.LIMITED):
        blockers.append("D1 Construct Validity below Limited")

    for dim in (Dimension.CONSTRUCT_VALIDITY, Dimension.EVIDENCE_INTEGRITY):
        if a.rating_for(dim) == DimensionRating.CRITICAL_CONCERN:
            blockers.append(f"{dim.value} is a Critical Concern")
    return blockers


def _c2_blockers(a: ClaimAssessment, governing: EvidenceGrade) -> list[str]:
    blockers: list[str] = []
    if not grade_at_least(governing, EvidenceGrade.ARTIFACT):
        blockers.append("evidence below E2 Artifact — no artifacts inspected")

    for dim in (
        Dimension.CONSTRUCT_VALIDITY,
        Dimension.EVIDENCE_INTEGRITY,
        Dimension.STATISTICAL_RELIABILITY,
    ):
        rating = a.rating_for(dim)
        if rating is None or not rating_at_least(rating, DimensionRating.ADEQUATE):
            blockers.append(f"{dim.value} below Adequate")

    if not a.uncertainty_characterised:
        blockers.append("uncertainty not characterised")

    if a.stochastic_system and (a.trials_per_item is None or a.trials_per_item < 2):
        blockers.append("fewer than 2 independent trials per item on a stochastic system")

    if a.has_critical_concern:
        concerns = [
            d.dimension.value
            for d in a.dimensions
            if d.rating == DimensionRating.CRITICAL_CONCERN
        ]
        blockers.append("unresolved Critical Concern on " + ", ".join(sorted(concerns)))

    return blockers


def _c3_blockers(a: ClaimAssessment, governing: EvidenceGrade) -> list[str]:
    blockers: list[str] = []
    if not grade_at_least(governing, EvidenceGrade.REPRODUCED):
        blockers.append("evidence below E3 — result not independently reproduced")
    if not a.reproduction_agreed:
        blockers.append("reproduction did not reach ERA outcome 'reproduced'")
    if not independence_at_least(a.independence, IndependencePosition.THIRD_PARTY):
        blockers.append(f"independence position {a.independence.value} below I2")

    d6 = a.rating_for(Dimension.EVALUATION_INDEPENDENCE)
    if d6 is None or not rating_at_least(d6, DimensionRating.ADEQUATE):
        blockers.append("D6 Evaluation Independence below Adequate")

    if not a.production_realism_assessed:
        blockers.append("D4 Production Realism not assessed")

    return blockers


def _c4_blockers(a: ClaimAssessment, governing: EvidenceGrade) -> list[str]:
    blockers: list[str] = []
    if governing is not EvidenceGrade.ADVERSARIALLY_VALIDATED:
        blockers.append("evidence below E4 — methodology not adversarially validated")

    below = [
        dim.value
        for dim in _ALL_DIMENSIONS
        if (r := a.rating_for(dim)) is None or not rating_at_least(r, DimensionRating.ADEQUATE)
    ]
    if below:
        blockers.append("dimensions below Adequate: " + ", ".join(below))

    if not a.production_constrained_execution:
        blockers.append("material evaluations not executed under production constraints")
    if not a.peg_resolved:
        blockers.append("PEG neither computed nor declared non-computable with a reason")
    if not a.failure_characterisation_complete:
        blockers.append("failure characterisation incomplete")
    if not a.mcef_stated:
        blockers.append("MCEF not stated")
    if not a.sealed_material_used:
        blockers.append("no sealed evaluation material held by the evaluator")

    return blockers


_LADDER = (
    (ConfidenceLevel.INDICATIVE, _c1_blockers),
    (ConfidenceLevel.SUPPORTED, _c2_blockers),
    (ConfidenceLevel.INDEPENDENTLY_VERIFIED, _c3_blockers),
    (ConfidenceLevel.ROBUSTLY_VERIFIED, _c4_blockers),
)


def derive_confidence(assessment: ClaimAssessment) -> ConfidenceResult:
    """Derive the ECL for a claim assessment.

    Walks the ladder from C1 upward, stopping at the first level whose
    preconditions are not all met. The level below that is the result.

    Args:
        assessment: the completed per-claim assessment.

    Returns:
        A :class:`ConfidenceResult` carrying the level, the governing evidence
        grade, the preconditions satisfied, and the blockers that capped it.
    """
    governing = weakest_grade(assessment.evidence_grades)
    level = ConfidenceLevel.UNSUBSTANTIATED
    satisfied: list[str] = []

    for candidate, check in _LADDER:
        blockers = check(assessment, governing)
        if blockers:
            return ConfidenceResult(
                level=level,
                governing_grade=governing,
                satisfied=tuple(satisfied),
                blocked_at=candidate,
                blockers=tuple(blockers),
            )
        satisfied.append(f"{candidate.value} preconditions satisfied.")
        level = candidate

    return ConfidenceResult(
        level=level,
        governing_grade=governing,
        satisfied=tuple(satisfied),
        blocked_at=None,
        blockers=(),
    )


def apply_confidence(assessment: ClaimAssessment) -> ClaimAssessment:
    """Return a copy of the assessment with ``confidence`` and rationale filled in."""
    result = derive_confidence(assessment)
    return assessment.model_copy(
        update={
            "confidence": result.level,
            "confidence_rationale": result.rationale,
        }
    )

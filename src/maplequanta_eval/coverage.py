"""Evidence Coverage.

The proportion of material claims supported at E2 Artifact or above.

Coverage measures the *availability* of examinable evidence. It says nothing
about whether the claims held: an engagement can reach 100% coverage and
conclude that every claim is unsupported. The two are reported side by side and
are never combined.
"""

from __future__ import annotations

from dataclasses import dataclass

from maplequanta_eval.models.claim import Claim, ClaimAssessment
from maplequanta_eval.models.common import (
    EvidenceGrade,
    grade_at_least,
    weakest_grade,
)


@dataclass(frozen=True)
class CoverageResult:
    """Evidence Coverage over the material claims in an engagement."""

    material_claims: int
    covered: int
    uncovered_claim_ids: tuple[str, ...]
    threshold: EvidenceGrade

    @property
    def ratio(self) -> float | None:
        if self.material_claims == 0:
            return None
        return self.covered / self.material_claims

    @property
    def summary(self) -> str:
        """Always ``n of N (x%)`` — never a bare percentage.

        A bare percentage invites the reader to imagine a precision the
        denominator does not support.
        """
        if self.material_claims == 0:
            return "No material claims recorded"
        return (
            f"{self.covered} of {self.material_claims} material claims "
            f"({self.ratio:.0%}) supported at {self.threshold.value} or above"
        )


def compute_coverage(
    claims: list[Claim],
    assessments: list[ClaimAssessment],
    threshold: EvidenceGrade = EvidenceGrade.ARTIFACT,
) -> CoverageResult:
    """Compute Evidence Coverage.

    Args:
        claims: the full claim register. Only claims with ``material=True``
            enter the denominator, and materiality is fixed before assessment
            so that the denominator cannot move once results are known.
        assessments: per-claim assessments.
        threshold: the grade at which a claim counts as covered. Default E2.

    Returns:
        A :class:`CoverageResult`. A material claim with no assessment counts
        as uncovered — absence of an assessment is absence of evidence.
    """
    by_claim = {a.claim_id: a for a in assessments}
    material = [c for c in claims if c.material]

    covered = 0
    uncovered: list[str] = []
    for claim in material:
        assessment = by_claim.get(claim.id)
        if assessment is None or not assessment.evidence_grades:
            uncovered.append(claim.id)
            continue
        if grade_at_least(weakest_grade(assessment.evidence_grades), threshold):
            covered += 1
        else:
            uncovered.append(claim.id)

    return CoverageResult(
        material_claims=len(material),
        covered=covered,
        uncovered_claim_ids=tuple(uncovered),
        threshold=threshold,
    )

from __future__ import annotations

from pathlib import Path

import pytest

from maplequanta_eval.models.claim import ClaimAssessment, DimensionAssessment
from maplequanta_eval.models.common import (
    Dimension,
    DimensionRating,
    EvidenceGrade,
    IndependencePosition,
)

EXAMPLE_DIR = Path(__file__).resolve().parents[1] / "examples" / "synthetic-procurement-agent"


@pytest.fixture
def example_dir() -> Path:
    return EXAMPLE_DIR


def all_dimensions(
    rating: DimensionRating = DimensionRating.ADEQUATE,
    grade: EvidenceGrade = EvidenceGrade.ADVERSARIALLY_VALIDATED,
) -> list[DimensionAssessment]:
    """Every dimension at the same rating and grade, for building test fixtures."""
    return [
        DimensionAssessment(
            dimension=dim,
            rating=rating,
            evidence_grade=grade,
            key_finding="fixture",
        )
        for dim in Dimension
    ]


def perfect_assessment(**overrides: object) -> ClaimAssessment:
    """A claim assessment that satisfies every C4 precondition.

    Tests knock out one precondition at a time and assert where the ladder
    stops, which is the property that makes the ECL rule auditable.
    """
    base: dict[str, object] = {
        "claim_id": "CL-TEST",
        "dimensions": all_dimensions(),
        "evidence_grades": [EvidenceGrade.ADVERSARIALLY_VALIDATED],
        "independence": IndependencePosition.THIRD_PARTY,
        "system_version_identified": True,
        "uncertainty_characterised": True,
        "trials_per_item": 3,
        "stochastic_system": True,
        "reproduction_agreed": True,
        "production_realism_assessed": True,
        "production_constrained_execution": True,
        "peg_resolved": True,
        "failure_characterisation_complete": True,
        "mcef_stated": True,
        "sealed_material_used": True,
    }
    base.update(overrides)
    return ClaimAssessment(**base)  # type: ignore[arg-type]

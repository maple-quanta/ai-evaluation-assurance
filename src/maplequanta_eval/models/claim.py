"""Claims and their assessment.

The unit of MQ-EVA assessment is a claim, not a system. ``ConfidenceLevel`` is
therefore a property of ``ClaimAssessment`` and never of a model or a vendor.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from maplequanta_eval.models.common import (
    ClaimFinding,
    ConfidenceLevel,
    Dimension,
    DimensionRating,
    EvidenceGrade,
    IndependencePosition,
)


class ClaimShape(BaseModel):
    """How a claim is expressed, which determines how it can be assessed."""

    model_config = ConfigDict(extra="forbid")

    kind: str = Field(
        default="quantified",
        description="quantified | comparative | categorical | economic",
    )
    operationalised_as: str | None = Field(
        default=None,
        description="Testable proposition agreed with the client. Required for categorical claims.",
    )


class Claim(BaseModel):
    """A material assertion about the system, recorded verbatim.

    ``text`` is stored as stated. Paraphrasing a claim during assessment is how
    a weak claim quietly becomes a defensible one.
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^CL-[A-Z0-9-]+$")
    text: str = Field(min_length=1, description="The claim, verbatim.")
    source: str = Field(min_length=1, description="Who made it, in what document, when.")
    source_date: str | None = None
    decision_supported: str | None = Field(
        default=None, description="The decision this claim is being used to justify."
    )
    population: str | None = Field(
        default=None, description="The population the claim covers, as stated."
    )
    material: bool = Field(
        default=True,
        description="Would the decision change if this claim were false? Fixed before assessment.",
    )
    shape: ClaimShape = Field(default_factory=ClaimShape)
    evidence_offered: list[str] = Field(
        default_factory=list, description="Evaluation record ids or evidence ids offered in support."
    )


class DimensionAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dimension: Dimension
    rating: DimensionRating
    evidence_grade: EvidenceGrade
    key_finding: str = Field(
        min_length=1,
        description="One sentence naming the specific defect or its absence.",
    )
    critical_concern_reason: str | None = Field(
        default=None,
        description="Required when rating is critical_concern.",
    )


class ClaimAssessment(BaseModel):
    """The assessment of one claim across the seven dimensions.

    ``confidence`` is not set by hand. It is derived by
    ``maplequanta_eval.confidence.derive_confidence`` from the fields below, so
    that the conclusion can be recomputed from its inputs by anyone holding the
    record.
    """

    model_config = ConfigDict(extra="forbid")

    claim_id: str = Field(pattern=r"^CL-[A-Z0-9-]+$")
    dimensions: list[DimensionAssessment] = Field(default_factory=list)
    evidence_grades: list[EvidenceGrade] = Field(
        default_factory=list,
        description="Grades of every element the finding depends on. The weakest governs.",
    )
    independence: IndependencePosition = IndependencePosition.SELF_EVALUATION
    system_version_identified: bool = False
    uncertainty_characterised: bool = False
    trials_per_item: int | None = Field(default=None, ge=1)
    stochastic_system: bool = True
    reproduction_agreed: bool = Field(
        default=False,
        description="True only where independent reproduction achieved ERA 'reproduced'.",
    )
    production_realism_assessed: bool = False
    production_constrained_execution: bool = False
    peg_resolved: bool = Field(
        default=False,
        description="PEG computed, or explicitly declared non-computable with a stated reason.",
    )
    failure_characterisation_complete: bool = False
    mcef_stated: bool = False
    sealed_material_used: bool = False
    finding: ClaimFinding = ClaimFinding.NOT_ASSESSED
    finding_rationale: str | None = None
    narrowed_claim: str | None = Field(
        default=None,
        description="Required when finding is partially_substantiated: the version that IS supported.",
    )
    confidence: ConfidenceLevel | None = Field(
        default=None, description="Derived, not asserted. See confidence.derive_confidence."
    )
    confidence_rationale: list[str] = Field(default_factory=list)

    def rating_for(self, dimension: Dimension) -> DimensionRating | None:
        for d in self.dimensions:
            if d.dimension == dimension:
                return d.rating
        return None

    @property
    def has_critical_concern(self) -> bool:
        return any(
            d.rating == DimensionRating.CRITICAL_CONCERN for d in self.dimensions
        )

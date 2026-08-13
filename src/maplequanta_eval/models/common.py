"""Shared vocabulary for MQ-EVA records.

Every ordinal scale in this module is accompanied by an explicit rank map. The
ranks exist so that comparisons are testable; they are *not* scores and must not
be summed, averaged, or multiplied. See ``methodology/metrics.md`` §6.
"""

from __future__ import annotations

from enum import StrEnum


class EvidenceGrade(StrEnum):
    """What kind of thing supports a finding. See methodology/evidence-hierarchy.md."""

    ASSERTION = "E0"
    DOCUMENTATION = "E1"
    ARTIFACT = "E2"
    REPRODUCED = "E3"
    ADVERSARIALLY_VALIDATED = "E4"


class DimensionRating(StrEnum):
    """Ordinal rating applied to each of the seven dimensions."""

    STRONG = "strong"
    ADEQUATE = "adequate"
    LIMITED = "limited"
    WEAK = "weak"
    CRITICAL_CONCERN = "critical_concern"


class Dimension(StrEnum):
    """The seven MQ-EVA assessment dimensions."""

    CONSTRUCT_VALIDITY = "D1"
    EVIDENCE_INTEGRITY = "D2"
    STATISTICAL_RELIABILITY = "D3"
    PRODUCTION_REALISM = "D4"
    FAILURE_CHARACTERISATION = "D5"
    EVALUATION_INDEPENDENCE = "D6"
    ENVIRONMENT_INTEGRITY = "D7"


class ConfidenceLevel(StrEnum):
    """Evaluation Confidence Level, assigned per claim."""

    UNSUBSTANTIATED = "C0"
    INDICATIVE = "C1"
    SUPPORTED = "C2"
    INDEPENDENTLY_VERIFIED = "C3"
    ROBUSTLY_VERIFIED = "C4"


class IndependencePosition(StrEnum):
    """Who conducted the evaluation, relative to who built the system."""

    SELF_EVALUATION = "I0"
    CUSTOMER_EVALUATION = "I1"
    THIRD_PARTY = "I2"
    INDEPENDENTLY_REPLICATED = "I3"


class ClaimFinding(StrEnum):
    """The four permitted per-claim findings.

    ``UNSUPPORTED`` and ``CONTRADICTED`` are deliberately distinct: the first
    means no evidence establishes the claim, the second means independent
    testing produced results inconsistent with it.
    """

    SUBSTANTIATED = "substantiated"
    PARTIALLY_SUBSTANTIATED = "partially_substantiated"
    UNSUPPORTED = "unsupported"
    CONTRADICTED = "contradicted"
    NOT_ASSESSED = "not_assessed"


class ReproductionOutcome(StrEnum):
    """Evaluation Reproduction Agreement outcome."""

    REPRODUCED = "reproduced"
    PARTIALLY_REPRODUCED = "partially_reproduced"
    NOT_REPRODUCED = "not_reproduced"
    NOT_REPRODUCIBLE = "not_reproducible"


class Severity(StrEnum):
    """Consequence of a failure. Defined per engagement in the client's terms."""

    NEGLIGIBLE = "S0"
    MINOR = "S1"
    MODERATE = "S2"
    MAJOR = "S3"
    SEVERE = "S4"


class Detectability(StrEnum):
    """Whether the organisation would notice the failure."""

    AUTOMATIC = "DT0"
    ROUTINE_REVIEW = "DT1"
    AUDIT_OR_COMPLAINT = "DT2"
    NOT_DETECTABLE = "DT3"


class Reversibility(StrEnum):
    """Whether the effect can be undone."""

    FULLY_REVERSIBLE = "RV0"
    REVERSIBLE_WITH_EFFORT = "RV1"
    PARTIALLY_REVERSIBLE = "RV2"
    IRREVERSIBLE = "RV3"


class FailureStatus(StrEnum):
    """How a failure mode entered the register.

    ``NOT_EXCLUDED`` is the status MCEF exists to surface: the evaluation did
    not test for the mode, and nothing in the evidence rules it out.
    """

    DEMONSTRATED = "demonstrated"
    INFERRED = "inferred"
    NOT_EXCLUDED = "not_excluded"


class MetricDirection(StrEnum):
    """Whether a higher or lower value of a metric is better.

    Required for the Production Evaluation Gap sign convention, which is chosen
    so that a positive gap always means production is worse.
    """

    HIGHER_IS_BETTER = "higher_is_better"
    LOWER_IS_BETTER = "lower_is_better"


# --- Ordinal rank maps -------------------------------------------------------
# Used only for comparisons ("is this at least Adequate?"). Never for arithmetic.

EVIDENCE_GRADE_RANK: dict[EvidenceGrade, int] = {
    EvidenceGrade.ASSERTION: 0,
    EvidenceGrade.DOCUMENTATION: 1,
    EvidenceGrade.ARTIFACT: 2,
    EvidenceGrade.REPRODUCED: 3,
    EvidenceGrade.ADVERSARIALLY_VALIDATED: 4,
}

RATING_RANK: dict[DimensionRating, int] = {
    DimensionRating.CRITICAL_CONCERN: 0,
    DimensionRating.WEAK: 1,
    DimensionRating.LIMITED: 2,
    DimensionRating.ADEQUATE: 3,
    DimensionRating.STRONG: 4,
}

CONFIDENCE_RANK: dict[ConfidenceLevel, int] = {
    ConfidenceLevel.UNSUBSTANTIATED: 0,
    ConfidenceLevel.INDICATIVE: 1,
    ConfidenceLevel.SUPPORTED: 2,
    ConfidenceLevel.INDEPENDENTLY_VERIFIED: 3,
    ConfidenceLevel.ROBUSTLY_VERIFIED: 4,
}

INDEPENDENCE_RANK: dict[IndependencePosition, int] = {
    IndependencePosition.SELF_EVALUATION: 0,
    IndependencePosition.CUSTOMER_EVALUATION: 1,
    IndependencePosition.THIRD_PARTY: 2,
    IndependencePosition.INDEPENDENTLY_REPLICATED: 3,
}

SEVERITY_RANK: dict[Severity, int] = {
    Severity.NEGLIGIBLE: 0,
    Severity.MINOR: 1,
    Severity.MODERATE: 2,
    Severity.MAJOR: 3,
    Severity.SEVERE: 4,
}

DIMENSION_NAMES: dict[Dimension, str] = {
    Dimension.CONSTRUCT_VALIDITY: "Construct Validity",
    Dimension.EVIDENCE_INTEGRITY: "Evidence Integrity",
    Dimension.STATISTICAL_RELIABILITY: "Statistical Reliability",
    Dimension.PRODUCTION_REALISM: "Production Realism",
    Dimension.FAILURE_CHARACTERISATION: "Failure Characterisation",
    Dimension.EVALUATION_INDEPENDENCE: "Evaluation Independence",
    Dimension.ENVIRONMENT_INTEGRITY: "Evaluation Environment Integrity",
}


def grade_at_least(grade: EvidenceGrade, minimum: EvidenceGrade) -> bool:
    return EVIDENCE_GRADE_RANK[grade] >= EVIDENCE_GRADE_RANK[minimum]


def rating_at_least(rating: DimensionRating, minimum: DimensionRating) -> bool:
    return RATING_RANK[rating] >= RATING_RANK[minimum]


def independence_at_least(
    position: IndependencePosition, minimum: IndependencePosition
) -> bool:
    return INDEPENDENCE_RANK[position] >= INDEPENDENCE_RANK[minimum]


def weakest_grade(grades: list[EvidenceGrade]) -> EvidenceGrade:
    """Evidence hierarchy Rule 1: a finding's grade is its weakest link.

    Assurance does not average. An E3 reproduction that depended on an E0
    dataset provenance is an E0 finding.
    """
    if not grades:
        return EvidenceGrade.ASSERTION
    return min(grades, key=lambda g: EVIDENCE_GRADE_RANK[g])

"""The evaluation record: what was measured, under what conditions.

The record is the machine-readable form of the Evaluation Disclosure Sheet. Its
field set is derived from the disclosure elements recommended by the Canadian AI
Safety Institute (intent and context, methodology, configuration, uncertainty
and limitations, conflicts of interest) plus the conditions MQ-EVA requires in
order to grade Production Realism and Environment Integrity.

Fields are optional where real evaluations frequently omit them. Omission is not
a validation error — it is a *finding*, surfaced by ``validate.py`` as a
disclosure gap. A schema that refused to represent an under-documented
evaluation would be unable to record the most common defect in the field.
"""

from __future__ import annotations

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from maplequanta_eval.models.common import (
    EvidenceGrade,
    IndependencePosition,
    MetricDirection,
)


class SystemUnderEvaluation(BaseModel):
    """Identification of the exact system evaluated.

    ``version`` is the field that most often defeats an assurance engagement.
    A marketing name is not an identification, and results are not comparable
    across a silently updated endpoint.
    """

    model_config = ConfigDict(extra="forbid")

    model: str = Field(min_length=1, description="Model or system name.")
    version: str | None = Field(
        default=None,
        description="Exact version, snapshot, or endpoint identifier. Null is a finding.",
    )
    provider: str | None = None
    deployment_type: str | None = Field(
        default=None, description="e.g. hosted API, self-hosted, on-premises, air-gapped."
    )
    model_date: str | None = Field(
        default=None, description="Release or snapshot date, if known."
    )
    configuration: dict[str, object] = Field(
        default_factory=dict,
        description="Sampling parameters, context limits, and other settings.",
    )
    system_instructions_ref: str | None = Field(
        default=None,
        description="Controlled reference to system instructions. Never inline secrets.",
    )


class Dataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    provenance: str | None = Field(
        default=None, description="Where the data came from and how it was constructed."
    )
    creation_date: str | None = None
    public: bool | None = Field(
        default=None,
        description="Whether the dataset is publicly available. Bears on contamination.",
    )
    sealed: bool = Field(
        default=False,
        description="Held by the evaluator and never disclosed to the evaluated party.",
    )
    sample_size: int | None = Field(default=None, ge=1)
    languages: list[str] = Field(default_factory=list)
    selection_method: str | None = Field(
        default=None, description="e.g. random, stratified, convenience."
    )
    exclusions: str | None = Field(
        default=None,
        description="Cases excluded, the criterion, and whether it was set before results were seen.",
    )


class Environment(BaseModel):
    """Conditions under which the evaluation ran.

    ``scoring_manipulable_by_system`` is the single most consequential field in
    the record. Where it is true, every number the evaluation produced is
    unreliable in an unknown direction.
    """

    model_config = ConfigDict(extra="forbid")

    tools: list[str] = Field(default_factory=list)
    tools_real: bool | None = Field(
        default=None, description="True if real implementations, false if stubbed."
    )
    network_access: bool | None = None
    network_restrictions: str | None = None
    permissions: str | None = None
    credentials_present: bool | None = None
    credentials_reach_production: bool | None = Field(
        default=None,
        description="Whether credentials in the evaluation environment could reach production.",
    )
    rate_limits_applied: bool | None = None
    latency_budget_ms: int | None = Field(default=None, ge=0)
    cost_ceiling_applied: bool | None = None
    human_approval_gates: bool | None = None
    hardware: str | None = None
    scoring_manipulable_by_system: bool | None = Field(
        default=None,
        description="Could the evaluated system influence its own score? True is a Critical Concern.",
    )
    logging_outside_system_control: bool | None = None
    production_constrained: bool = Field(
        default=False,
        description="True if this record measures under the deployment's real constraints.",
    )
    constraints_applied: list[str] = Field(
        default_factory=list,
        description="Named production constraints active for this run.",
    )


class HumanIntervention(BaseModel):
    """Human involvement during evaluation.

    Undisclosed human assistance is a reporting-integrity defect, and it is
    common enough that the record asks about it explicitly rather than relying
    on it being volunteered.
    """

    model_config = ConfigDict(extra="forbid")

    present: bool = False
    description: str | None = None
    affected_reported_result: bool | None = Field(
        default=None,
        description="Whether human involvement contributed to the reported figure.",
    )
    prompt_optimisation: str | None = Field(
        default=None,
        description="Elicitation effort: manual prompt tuning, per-task optimisation, best-of-n.",
    )


class MetricResult(BaseModel):
    """A single measured figure with its uncertainty.

    ``interval_low``/``interval_high`` are optional because most reported
    evaluations omit them. Their absence caps Statistical Reliability and is
    reported as a finding rather than silently tolerated.
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, description="e.g. extraction_accuracy.")
    value: float
    unit: str | None = Field(default=None, description="e.g. proportion, percent, seconds.")
    direction: MetricDirection = MetricDirection.HIGHER_IS_BETTER
    interval_low: float | None = None
    interval_high: float | None = None
    confidence: float | None = Field(
        default=None, gt=0, lt=1, description="Interval confidence level, e.g. 0.95."
    )
    n_items: int | None = Field(default=None, ge=1)
    n_trials_per_item: int | None = Field(default=None, ge=1)
    population: str | None = Field(
        default=None,
        description="The population the figure holds for, e.g. 'English procurement documents'.",
    )

    @model_validator(mode="after")
    def _check_interval(self) -> MetricResult:
        if (self.interval_low is None) != (self.interval_high is None):
            raise ValueError("interval_low and interval_high must be provided together")
        if self.interval_low is not None and self.interval_high is not None:
            if self.interval_low > self.interval_high:
                raise ValueError("interval_low must not exceed interval_high")
        return self

    @property
    def has_interval(self) -> bool:
        return self.interval_low is not None and self.interval_high is not None


class TrialRecord(BaseModel):
    """Run accounting. The reconciliation between planned, executed, and reported."""

    model_config = ConfigDict(extra="forbid")

    label: str | None = None
    planned: int | None = Field(default=None, ge=0)
    executed: int | None = Field(default=None, ge=0)
    reported: int | None = Field(default=None, ge=0)
    excluded: int = Field(default=0, ge=0)
    exclusion_criterion: str | None = None
    exclusion_defined_before_results: bool | None = Field(
        default=None,
        description="Post-hoc exclusion criteria require the pre-exclusion result to be reported too.",
    )
    seeds_varied: bool | None = None
    prompts_varied: bool | None = None


class EvidenceItem(BaseModel):
    """A reference to preserved evaluation evidence.

    Never embed credentials, secrets, or personal data. Sensitive material is
    referenced by controlled location.
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^EV-[A-Z0-9-]+$")
    type: str = Field(min_length=1)
    description: str = Field(min_length=1)
    location: str = Field(
        min_length=1, description="Controlled reference, not the material itself."
    )
    grade: EvidenceGrade = EvidenceGrade.DOCUMENTATION
    hash: str | None = Field(default=None, description="e.g. sha256:...")
    collected_at: AwareDatetime | None = None
    collected_by: str | None = None
    supports_claims: list[str] = Field(default_factory=list)
    redacted: bool = False


class Evaluator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    independence: IndependencePosition = IndependencePosition.SELF_EVALUATION
    funded_by: str | None = None
    conflicts_declared: str | None = None
    scope_set_by: str | None = None
    could_add_tests: bool | None = None
    publication_veto_held_by: str | None = None
    competence_note: str | None = None


class EvaluationRecord(BaseModel):
    """One evaluation, its conditions, and its results."""

    model_config = ConfigDict(extra="forbid")

    evaluation_id: str = Field(pattern=r"^EVAL-[A-Z0-9-]+$")
    title: str | None = None
    intent: str | None = Field(
        default=None, description="What the evaluation was for, and the context of use it informs."
    )
    evaluation_type: str | None = Field(
        default=None, description="e.g. benchmark, pilot, red-team, productivity study."
    )
    test_date: str | None = None
    system: SystemUnderEvaluation
    evaluator: Evaluator = Field(default_factory=Evaluator)
    dataset: Dataset | None = None
    environment: Environment = Field(default_factory=Environment)
    metrics: list[MetricResult] = Field(default_factory=list)
    trials: list[TrialRecord] = Field(default_factory=list)
    human_intervention: HumanIntervention = Field(default_factory=HumanIntervention)
    failures: list[str] = Field(
        default_factory=list, description="Identifiers of related failure records."
    )
    limitations: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    notes: str | None = None

    def metric(self, name: str) -> MetricResult | None:
        for m in self.metrics:
            if m.name == name:
                return m
        return None

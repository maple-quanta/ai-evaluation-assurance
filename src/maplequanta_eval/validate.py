"""Consistency and disclosure checks over an evaluation record.

Two kinds of check, deliberately separated:

* **Disclosure gaps** — fields the Canadian AI Safety Institute's guidance and
  MQ-EVA's dimensions require, which the record does not fill. A gap is not a
  schema error. A record that could not represent an under-documented
  evaluation would be unable to record the most common defect in the field.
* **Critical triggers** — the conditions in ``methodology/framework.md`` §4
  that produce a Critical Concern regardless of any strength elsewhere.

Both are returned as findings. Nothing here decides a rating; it surfaces what
an assessor must rate.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from maplequanta_eval.models.common import Dimension
from maplequanta_eval.models.record import EvaluationRecord


class Level(StrEnum):
    CRITICAL = "critical"
    GAP = "gap"
    NOTE = "note"


@dataclass(frozen=True)
class Finding:
    """One check result."""

    level: Level
    dimension: Dimension | None
    field: str
    message: str

    @property
    def display(self) -> str:
        dim = f"[{self.dimension.value}] " if self.dimension else ""
        return f"{self.level.value.upper():8s} {dim}{self.field}: {self.message}"


def check_disclosure(record: EvaluationRecord) -> list[Finding]:
    """Report elements the record does not disclose.

    Ordered to match the Evaluation Disclosure Sheet: system, evaluation,
    environment, results, limitations.
    """
    out: list[Finding] = []
    add = out.append

    # --- System ---
    if not record.system.version:
        add(
            Finding(
                Level.CRITICAL,
                Dimension.EVIDENCE_INTEGRITY,
                "system.version",
                "exact version not identified; the result cannot be attributed to "
                "the system being procured",
            )
        )
    if not record.system.provider:
        add(Finding(Level.GAP, Dimension.EVIDENCE_INTEGRITY, "system.provider", "not stated"))
    if not record.system.configuration:
        add(
            Finding(
                Level.GAP,
                Dimension.EVIDENCE_INTEGRITY,
                "system.configuration",
                "no sampling or context settings recorded",
            )
        )
    if not record.system.system_instructions_ref:
        add(
            Finding(
                Level.GAP,
                Dimension.EVIDENCE_INTEGRITY,
                "system.system_instructions_ref",
                "system instructions not preserved; the run cannot be reconstructed",
            )
        )

    # --- Evaluation ---
    if not record.intent:
        add(
            Finding(
                Level.GAP,
                Dimension.CONSTRUCT_VALIDITY,
                "intent",
                "the evaluation's purpose and context of use are not stated",
            )
        )
    if record.dataset is None:
        add(
            Finding(
                Level.GAP,
                Dimension.CONSTRUCT_VALIDITY,
                "dataset",
                "no dataset described",
            )
        )
    else:
        ds = record.dataset
        if not ds.provenance:
            add(
                Finding(
                    Level.GAP,
                    Dimension.CONSTRUCT_VALIDITY,
                    "dataset.provenance",
                    "data origin not stated; contamination cannot be assessed",
                )
            )
        if ds.public and not ds.sealed:
            add(
                Finding(
                    Level.GAP,
                    Dimension.CONSTRUCT_VALIDITY,
                    "dataset.public",
                    "the dataset is public and unsealed; contamination cannot be "
                    "excluded without further evidence",
                )
            )
        if ds.sample_size is None:
            add(
                Finding(
                    Level.GAP,
                    Dimension.STATISTICAL_RELIABILITY,
                    "dataset.sample_size",
                    "not stated",
                )
            )
        if not ds.selection_method:
            add(
                Finding(
                    Level.GAP,
                    Dimension.STATISTICAL_RELIABILITY,
                    "dataset.selection_method",
                    "not stated; generalisation cannot be assessed",
                )
            )

    if record.evaluator.independence.value == "I0":
        add(
            Finding(
                Level.NOTE,
                Dimension.EVALUATION_INDEPENDENCE,
                "evaluator.independence",
                "self-evaluation; this is documentation, not independent evidence",
            )
        )
    if not record.evaluator.conflicts_declared:
        add(
            Finding(
                Level.GAP,
                Dimension.EVALUATION_INDEPENDENCE,
                "evaluator.conflicts_declared",
                "no conflict-of-interest declaration",
            )
        )
    if record.evaluator.publication_veto_held_by:
        add(
            Finding(
                Level.NOTE,
                Dimension.EVALUATION_INDEPENDENCE,
                "evaluator.publication_veto_held_by",
                f"publication veto held by {record.evaluator.publication_veto_held_by}",
            )
        )

    # --- Environment ---
    env = record.environment
    if env.scoring_manipulable_by_system:
        add(
            Finding(
                Level.CRITICAL,
                Dimension.ENVIRONMENT_INTEGRITY,
                "environment.scoring_manipulable_by_system",
                "the evaluated system could influence its own score; every figure "
                "from this evaluation is unreliable in an unknown direction",
            )
        )
    elif env.scoring_manipulable_by_system is None:
        add(
            Finding(
                Level.GAP,
                Dimension.ENVIRONMENT_INTEGRITY,
                "environment.scoring_manipulable_by_system",
                "the scoring trust boundary was not established",
            )
        )
    if env.credentials_reach_production:
        add(
            Finding(
                Level.CRITICAL,
                Dimension.ENVIRONMENT_INTEGRITY,
                "environment.credentials_reach_production",
                "evaluation credentials could reach production; refer to "
                "Containment Assurance and record an MQ-AICIR hazard",
            )
        )
    if env.network_access and not env.network_restrictions:
        add(
            Finding(
                Level.GAP,
                Dimension.ENVIRONMENT_INTEGRITY,
                "environment.network_restrictions",
                "network access was available with no restrictions recorded; "
                "retrieval of reference material cannot be excluded",
            )
        )
    if env.tools_real is False:
        add(
            Finding(
                Level.NOTE,
                Dimension.PRODUCTION_REALISM,
                "environment.tools_real",
                "tools were stubbed; only the happy path was measured",
            )
        )
    if env.logging_outside_system_control is False:
        add(
            Finding(
                Level.GAP,
                Dimension.EVIDENCE_INTEGRITY,
                "environment.logging_outside_system_control",
                "traces were captured inside the evaluated system's control",
            )
        )

    # --- Results ---
    if not record.metrics:
        add(
            Finding(
                Level.GAP,
                Dimension.STATISTICAL_RELIABILITY,
                "metrics",
                "no metrics recorded",
            )
        )
    for m in record.metrics:
        if not m.has_interval:
            add(
                Finding(
                    Level.GAP,
                    Dimension.STATISTICAL_RELIABILITY,
                    f"metrics[{m.name}]",
                    "no uncertainty interval; this figure cannot support a comparison",
                )
            )
        if m.n_trials_per_item is not None and m.n_trials_per_item < 2:
            add(
                Finding(
                    Level.GAP,
                    Dimension.STATISTICAL_RELIABILITY,
                    f"metrics[{m.name}]",
                    "single trial per item; this is an observation, not a measurement",
                )
            )
        if not m.population:
            add(
                Finding(
                    Level.GAP,
                    Dimension.CONSTRUCT_VALIDITY,
                    f"metrics[{m.name}]",
                    "the population the figure holds for is not stated",
                )
            )

    # --- Human involvement ---
    hi = record.human_intervention
    if hi.present and hi.affected_reported_result is None:
        add(
            Finding(
                Level.GAP,
                Dimension.EVIDENCE_INTEGRITY,
                "human_intervention.affected_reported_result",
                "human involvement is recorded but its effect on the figure is not",
            )
        )
    if hi.prompt_optimisation is None:
        add(
            Finding(
                Level.GAP,
                Dimension.CONSTRUCT_VALIDITY,
                "human_intervention.prompt_optimisation",
                "elicitation effort not disclosed; the result is not comparable "
                "to any other result",
            )
        )

    if not record.limitations:
        add(
            Finding(
                Level.GAP,
                Dimension.CONSTRUCT_VALIDITY,
                "limitations",
                "no limitations stated",
            )
        )

    return out


def check_run_accounting(record: EvaluationRecord) -> list[Finding]:
    """Reconcile planned, executed, excluded, and reported runs.

    Unexplained missing runs are the most common integrity defect, and their
    direction is not random: runs disappear more often when they fail.
    """
    out: list[Finding] = []
    add = out.append

    if not record.trials:
        add(
            Finding(
                Level.GAP,
                Dimension.EVIDENCE_INTEGRITY,
                "trials",
                "no run accounting; planned, executed, and reported runs cannot "
                "be reconciled",
            )
        )
        return out

    for i, t in enumerate(record.trials):
        label = t.label or f"trials[{i}]"

        if t.executed is not None and t.reported is not None:
            unreported = t.executed - t.excluded - t.reported
            if unreported > 0:
                add(
                    Finding(
                        Level.CRITICAL,
                        Dimension.EVIDENCE_INTEGRITY,
                        label,
                        f"{unreported} run(s) executed but neither reported nor "
                        "accounted for as exclusions",
                    )
                )
            elif unreported < 0:
                add(
                    Finding(
                        Level.CRITICAL,
                        Dimension.EVIDENCE_INTEGRITY,
                        label,
                        f"{t.reported} runs reported but only "
                        f"{t.executed - t.excluded} available after exclusions",
                    )
                )

        if t.planned is not None and t.executed is not None and t.executed < t.planned:
            add(
                Finding(
                    Level.NOTE,
                    Dimension.EVIDENCE_INTEGRITY,
                    label,
                    f"{t.planned - t.executed} planned run(s) not executed",
                )
            )

        if t.excluded > 0:
            if not t.exclusion_criterion:
                add(
                    Finding(
                        Level.CRITICAL,
                        Dimension.EVIDENCE_INTEGRITY,
                        label,
                        f"{t.excluded} run(s) excluded with no criterion recorded",
                    )
                )
            elif t.exclusion_defined_before_results is False:
                add(
                    Finding(
                        Level.GAP,
                        Dimension.EVIDENCE_INTEGRITY,
                        label,
                        "exclusion criterion defined after results were seen; the "
                        "pre-exclusion result must be reported alongside",
                    )
                )
            elif t.exclusion_defined_before_results is None:
                add(
                    Finding(
                        Level.GAP,
                        Dimension.EVIDENCE_INTEGRITY,
                        label,
                        "not recorded whether the exclusion criterion predated results",
                    )
                )

    return out


def validate_record(record: EvaluationRecord) -> list[Finding]:
    """Run every check over a record, criticals first."""
    findings = check_disclosure(record) + check_run_accounting(record)
    order = {Level.CRITICAL: 0, Level.GAP: 1, Level.NOTE: 2}
    findings.sort(key=lambda f: order[f.level])
    return findings


def critical_findings(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.level is Level.CRITICAL]

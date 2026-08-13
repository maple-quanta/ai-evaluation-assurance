"""Disclosure gaps, run accounting, and record validation."""

from __future__ import annotations

import pytest

from maplequanta_eval.models.common import Dimension
from maplequanta_eval.models.record import (
    Dataset,
    Environment,
    EvaluationRecord,
    HumanIntervention,
    MetricResult,
    SystemUnderEvaluation,
    TrialRecord,
)
from maplequanta_eval.validate import Level, critical_findings, validate_record


def _minimal(**overrides) -> EvaluationRecord:
    base = {
        "evaluation_id": "EVAL-T1",
        "system": SystemUnderEvaluation(model="M", version="v1"),
    }
    base.update(overrides)
    return EvaluationRecord(**base)


def _fields(findings, level: Level | None = None) -> set[str]:
    return {f.field for f in findings if level is None or f.level is level}


# --- Model constraints ------------------------------------------------------


def test_metric_interval_bounds_must_be_supplied_together():
    with pytest.raises(ValueError):
        MetricResult(name="accuracy", value=0.9, interval_low=0.85)


def test_metric_interval_bounds_must_be_ordered():
    with pytest.raises(ValueError):
        MetricResult(name="accuracy", value=0.9, interval_low=0.95, interval_high=0.85)


def test_evaluation_id_pattern_is_enforced():
    with pytest.raises(ValueError):
        EvaluationRecord(
            evaluation_id="not-an-id",
            system=SystemUnderEvaluation(model="M"),
        )


def test_unknown_fields_are_rejected():
    with pytest.raises(ValueError):
        SystemUnderEvaluation(model="M", unexpected_field="x")


# --- Disclosure -------------------------------------------------------------


def test_missing_version_is_critical():
    record = _minimal(system=SystemUnderEvaluation(model="M", version=None))
    findings = validate_record(record)
    assert "system.version" in _fields(findings, Level.CRITICAL)


def test_manipulable_scoring_is_critical():
    record = _minimal(environment=Environment(scoring_manipulable_by_system=True))
    criticals = critical_findings(validate_record(record))
    assert any(f.field == "environment.scoring_manipulable_by_system" for f in criticals)
    assert any(f.dimension is Dimension.ENVIRONMENT_INTEGRITY for f in criticals)


def test_unestablished_scoring_boundary_is_a_gap_not_a_critical():
    record = _minimal(environment=Environment(scoring_manipulable_by_system=None))
    findings = validate_record(record)
    assert "environment.scoring_manipulable_by_system" in _fields(findings, Level.GAP)
    assert not critical_findings(findings)


def test_production_reaching_credentials_are_critical():
    record = _minimal(environment=Environment(credentials_reach_production=True))
    assert any(
        f.field == "environment.credentials_reach_production"
        for f in critical_findings(validate_record(record))
    )


def test_unrestricted_network_access_is_flagged():
    record = _minimal(
        environment=Environment(network_access=True, network_restrictions=None)
    )
    assert "environment.network_restrictions" in _fields(validate_record(record))


def test_public_unsealed_dataset_is_flagged_for_contamination():
    record = _minimal(dataset=Dataset(name="public benchmark", public=True, sealed=False))
    messages = [f.message for f in validate_record(record) if f.field == "dataset.public"]
    assert messages and "contamination" in messages[0]


def test_sealed_public_dataset_is_not_flagged():
    record = _minimal(dataset=Dataset(name="benchmark", public=True, sealed=True))
    assert "dataset.public" not in _fields(validate_record(record))


def test_missing_interval_is_flagged_for_each_metric():
    record = _minimal(metrics=[MetricResult(name="accuracy", value=0.93)])
    assert any("metrics[accuracy]" == f.field for f in validate_record(record))


def test_single_trial_per_item_is_flagged():
    record = _minimal(
        metrics=[MetricResult(name="accuracy", value=0.93, n_trials_per_item=1)]
    )
    messages = [f.message for f in validate_record(record) if f.field == "metrics[accuracy]"]
    assert any("observation, not a measurement" in m for m in messages)


def test_undisclosed_elicitation_is_flagged():
    record = _minimal()
    assert "human_intervention.prompt_optimisation" in _fields(validate_record(record))


def test_human_involvement_without_stated_effect_is_flagged():
    record = _minimal(
        human_intervention=HumanIntervention(
            present=True, description="analyst adjusted prompts", prompt_optimisation="ad hoc"
        )
    )
    assert "human_intervention.affected_reported_result" in _fields(validate_record(record))


# --- Run accounting ---------------------------------------------------------


def test_unreported_runs_are_critical():
    record = _minimal(
        trials=[TrialRecord(label="main", planned=400, executed=400, reported=362, excluded=0)]
    )
    criticals = critical_findings(validate_record(record))
    assert any("38 run(s) executed but neither reported" in f.message for f in criticals)


def test_exclusions_without_a_criterion_are_critical():
    record = _minimal(
        trials=[
            TrialRecord(
                label="main", planned=400, executed=400, reported=362,
                excluded=38, exclusion_criterion=None,
            )
        ]
    )
    assert any(
        "no criterion recorded" in f.message for f in critical_findings(validate_record(record))
    )


def test_documented_exclusions_reconcile_cleanly():
    record = _minimal(
        trials=[
            TrialRecord(
                label="main", planned=400, executed=400, reported=362,
                excluded=38, exclusion_criterion="timeout",
                exclusion_defined_before_results=True,
            )
        ]
    )
    assert not [f for f in critical_findings(validate_record(record)) if f.field == "main"]


def test_reporting_more_runs_than_were_executed_is_critical():
    record = _minimal(
        trials=[TrialRecord(label="main", executed=100, reported=120, excluded=0)]
    )
    assert any("only 100 available" in f.message for f in critical_findings(validate_record(record)))


def test_post_hoc_exclusion_criterion_is_flagged():
    record = _minimal(
        trials=[
            TrialRecord(
                label="main", executed=100, reported=90, excluded=10,
                exclusion_criterion="low confidence",
                exclusion_defined_before_results=False,
            )
        ]
    )
    messages = [f.message for f in validate_record(record) if f.field == "main"]
    assert any("after results were seen" in m for m in messages)


def test_absent_run_accounting_is_itself_a_gap():
    assert "trials" in _fields(validate_record(_minimal()), Level.GAP)


def test_findings_are_ordered_criticals_first():
    record = _minimal(system=SystemUnderEvaluation(model="M", version=None))
    findings = validate_record(record)
    assert findings[0].level is Level.CRITICAL

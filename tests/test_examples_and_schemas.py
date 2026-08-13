"""The worked example validates, the schemas match the models, and reports render."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

from maplequanta_eval import io
from maplequanta_eval.confidence import derive_confidence
from maplequanta_eval.coverage import compute_coverage
from maplequanta_eval.exposure import build_profile, determine_mcef
from maplequanta_eval.gap import compute_peg
from maplequanta_eval.models.claim import Claim, ClaimAssessment
from maplequanta_eval.models.common import (
    ClaimFinding,
    ConfidenceLevel,
    FailureStatus,
    Severity,
)
from maplequanta_eval.models.failure import FailureRecord
from maplequanta_eval.models.record import EvaluationRecord
from maplequanta_eval.reporting import markdown
from maplequanta_eval.validate import critical_findings, validate_record

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"


# --- Schemas ----------------------------------------------------------------


@pytest.mark.parametrize(
    "model,filename",
    [
        (EvaluationRecord, "evaluation-record.schema.json"),
        (Claim, "evaluation-claim.schema.json"),
        (ClaimAssessment, "claim-assessment.schema.json"),
        (FailureRecord, "failure-record.schema.json"),
    ],
)
def test_published_schema_matches_the_model(model: type, filename: str):
    """The models are the source of truth; regenerate with scripts/generate_schemas.py."""
    published = json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))
    current = model.model_json_schema(mode="validation")
    assert published["properties"] == current["properties"], (
        f"{filename} has drifted from the model; run scripts/generate_schemas.py"
    )
    assert published.get("required", []) == current.get("required", [])


@pytest.mark.parametrize(
    "filename",
    [
        "evaluation-record.schema.json",
        "evaluation-claim.schema.json",
        "claim-assessment.schema.json",
        "failure-record.schema.json",
    ],
)
def test_schemas_are_valid_json_schema(filename: str):
    schema = json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)


def test_example_records_validate_against_the_published_schema(example_dir: Path):
    schema = json.loads(
        (SCHEMA_DIR / "evaluation-record.schema.json").read_text(encoding="utf-8")
    )
    validator = jsonschema.Draft202012Validator(schema)
    for name in (
        "evaluation-vendor.json",
        "evaluation-laboratory.json",
        "evaluation-production.json",
    ):
        validator.validate(json.loads((example_dir / name).read_text(encoding="utf-8")))


def test_schema_rejects_a_record_missing_a_required_field():
    schema = json.loads(
        (SCHEMA_DIR / "evaluation-record.schema.json").read_text(encoding="utf-8")
    )
    validator = jsonschema.Draft202012Validator(schema)
    with pytest.raises(jsonschema.ValidationError):
        validator.validate({"title": "no id, no system"})


def test_generate_schemas_script_is_idempotent():
    before = {p.name: p.read_text(encoding="utf-8") for p in SCHEMA_DIR.glob("*.json")}
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_schemas.py")],
        check=True,
        capture_output=True,
    )
    after = {p.name: p.read_text(encoding="utf-8") for p in SCHEMA_DIR.glob("*.json")}
    assert before == after


# --- The worked example -----------------------------------------------------


def test_example_loads(example_dir: Path):
    assert len(io.load_claims(example_dir / "claims.json")) == 6
    assert len(io.load_assessments(example_dir / "assessments.json")) == 5
    assert len(io.load_failures(example_dir / "failures.json")) == 4


def test_vendor_record_surfaces_the_undisclosed_exclusions(example_dir: Path):
    record = io.load_evaluation(example_dir / "evaluation-vendor.json")
    criticals = critical_findings(validate_record(record))
    messages = " ".join(f.message for f in criticals)
    assert "38 run(s)" in messages
    assert "version not identified" in messages


def test_maple_quanta_records_have_no_critical_findings(example_dir: Path):
    for name in ("evaluation-laboratory.json", "evaluation-production.json"):
        record = io.load_evaluation(example_dir / name)
        assert not critical_findings(validate_record(record)), name


def test_example_confidence_levels(example_dir: Path):
    """The published ECLs are reproducible from the published assessments."""
    expected = {
        "CL-01": ConfidenceLevel.UNSUBSTANTIATED,
        "CL-02": ConfidenceLevel.UNSUBSTANTIATED,
        "CL-03": ConfidenceLevel.INDICATIVE,
        "CL-04": ConfidenceLevel.UNSUBSTANTIATED,
        "CL-05": ConfidenceLevel.INDEPENDENTLY_VERIFIED,
    }
    for assessment in io.load_assessments(example_dir / "assessments.json"):
        assert derive_confidence(assessment).level is expected[assessment.claim_id]


def test_partially_substantiated_claim_states_its_narrowed_form(example_dir: Path):
    for assessment in io.load_assessments(example_dir / "assessments.json"):
        if assessment.finding is ClaimFinding.PARTIALLY_SUBSTANTIATED:
            assert assessment.narrowed_claim


def test_example_peg_is_computable_and_carries_an_interval(example_dir: Path):
    lab = io.load_evaluation(example_dir / "evaluation-laboratory.json")
    prod = io.load_evaluation(example_dir / "evaluation-production.json")
    deltas = io.load_json(example_dir / "paired-deltas.json")
    assert isinstance(deltas, list)

    result = compute_peg(lab, prod, "extraction_accuracy", paired_deltas=[float(d) for d in deltas])
    assert result.computable
    assert result.gap == pytest.approx(0.12, abs=1e-9)
    assert result.interval is not None
    assert result.interval.low > 0, "the gap interval should exclude zero"
    assert not any("differs from the aggregate gap" in w for w in result.warnings)


def test_vendor_figure_is_not_commensurable_with_the_production_measurement(example_dir: Path):
    """The headline 93% → 76% comparison is not a PEG, and the tooling says so."""
    vendor = io.load_evaluation(example_dir / "evaluation-vendor.json")
    prod = io.load_evaluation(example_dir / "evaluation-production.json")
    result = compute_peg(vendor, prod, "extraction_accuracy")
    assert not result.computable
    assert result.reason


def test_example_mcef_is_driven_by_the_untested_mode(example_dir: Path):
    failures = io.load_failures(example_dir / "failures.json")
    mcef = determine_mcef(failures)
    assert mcef.severity is Severity.SEVERE
    assert mcef.status is FailureStatus.NOT_EXCLUDED
    assert mcef.failure_id == "FR-04"


def test_example_coverage(example_dir: Path):
    result = compute_coverage(
        io.load_claims(example_dir / "claims.json"),
        io.load_assessments(example_dir / "assessments.json"),
    )
    assert result.material_claims == 5
    assert result.covered == 4
    assert result.uncovered_claim_ids == ("CL-02",)


# --- Reporting --------------------------------------------------------------


def test_scorecard_has_no_total_row(example_dir: Path):
    assessments = io.load_assessments(example_dir / "assessments.json")
    table = markdown.render_scorecard(assessments[0])
    lowered = table.lower()
    assert "total" not in lowered
    assert "average" not in lowered
    assert "overall" not in lowered


def test_scorecard_lists_all_seven_dimensions(example_dir: Path):
    assessments = io.load_assessments(example_dir / "assessments.json")
    table = markdown.render_scorecard(assessments[0])
    for code in ("D1", "D2", "D3", "D4", "D5", "D6", "D7"):
        assert code in table


def test_report_renders_and_carries_the_not_a_certification_notice(example_dir: Path):
    claims = io.load_claims(example_dir / "claims.json")
    assessments = io.load_assessments(example_dir / "assessments.json")
    failures = io.load_failures(example_dir / "failures.json")

    text = markdown.render_report(
        title="Test",
        claims=claims,
        assessments=assessments,
        findings=validate_record(io.load_evaluation(example_dir / "evaluation-vendor.json")),
        profile=build_profile(failures),
        mcef=determine_mcef(failures),
        coverage=compute_coverage(claims, assessments),
    )
    assert "not a certification" in text
    assert "not an accredited certification body" in text
    assert "Contradicted" in text
    assert "MCEF" in text


def test_report_distinguishes_unsupported_from_contradicted(example_dir: Path):
    claims = io.load_claims(example_dir / "claims.json")
    assessments = io.load_assessments(example_dir / "assessments.json")
    text = markdown.render_claim_register(claims, assessments)
    assert "Unsupported" in text
    assert "Contradicted" in text

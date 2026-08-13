"""Command-line interface for MQ-EVA tooling.

    mq-eva validate    evaluation-record.json
    mq-eva confidence  assessments.json
    mq-eva coverage    claims.json assessments.json
    mq-eva peg         lab.json prod.json --metric extraction_accuracy
    mq-eva failures    failures.json
    mq-eva report      claims.json assessments.json [options]

Local-first: every command reads and writes local files only. Nothing is
transmitted anywhere.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from maplequanta_eval import io
from maplequanta_eval.confidence import derive_confidence
from maplequanta_eval.coverage import compute_coverage
from maplequanta_eval.exposure import build_profile, determine_mcef
from maplequanta_eval.gap import compute_peg
from maplequanta_eval.reporting import markdown
from maplequanta_eval.validate import Level, validate_record

app = typer.Typer(
    add_completion=False,
    help="Maple Quanta Evaluation Assurance (MQ-EVA) tooling. All processing is local.",
)


@app.command()
def validate(
    record: Annotated[Path, typer.Argument(help="Path to an evaluation record JSON file.")],
    strict: Annotated[
        bool, typer.Option(help="Exit non-zero when any critical finding is present.")
    ] = False,
) -> None:
    """Check an evaluation record for disclosure gaps and integrity defects."""
    evaluation = io.load_evaluation(record)
    findings = validate_record(evaluation)

    typer.echo(f"Evaluation: {evaluation.evaluation_id}")
    typer.echo(f"System:     {evaluation.system.model} {evaluation.system.version or '(version not identified)'}")
    typer.echo("")

    if not findings:
        typer.echo("No disclosure gaps or integrity defects identified.")
        return

    for finding in findings:
        typer.echo(finding.display)

    criticals = sum(1 for f in findings if f.level is Level.CRITICAL)
    gaps = sum(1 for f in findings if f.level is Level.GAP)
    typer.echo("")
    typer.echo(f"{criticals} critical, {gaps} disclosure gap(s), {len(findings)} total.")

    if strict and criticals:
        raise typer.Exit(code=1)


@app.command()
def confidence(
    assessments: Annotated[Path, typer.Argument(help="Path to claim assessment JSON.")],
    write: Annotated[
        Path | None, typer.Option(help="Write assessments back with derived ECL.")
    ] = None,
) -> None:
    """Derive the Evaluation Confidence Level for each claim assessment."""
    records = io.load_assessments(assessments)
    updated = []
    for assessment in records:
        result = derive_confidence(assessment)
        typer.echo(f"{assessment.claim_id}: {result.level.value}")
        for line in result.rationale:
            typer.echo(f"  - {line}")
        typer.echo("")
        updated.append(
            assessment.model_copy(
                update={"confidence": result.level, "confidence_rationale": result.rationale}
            )
        )

    if write is not None:
        payload = [json.loads(a.model_dump_json()) for a in updated]
        Path(write).parent.mkdir(parents=True, exist_ok=True)
        Path(write).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        typer.echo(f"Wrote {len(updated)} assessment(s) to {write}")


@app.command()
def coverage(
    claims: Annotated[Path, typer.Argument(help="Path to the claim register JSON.")],
    assessments: Annotated[Path, typer.Argument(help="Path to claim assessment JSON.")],
) -> None:
    """Compute Evidence Coverage over material claims."""
    result = compute_coverage(io.load_claims(claims), io.load_assessments(assessments))
    typer.echo(result.summary + ".")
    if result.uncovered_claim_ids:
        typer.echo("Not covered: " + ", ".join(result.uncovered_claim_ids))
    typer.echo("")
    typer.echo("Coverage measures the availability of examinable evidence, not whether the claims held.")


@app.command()
def peg(
    laboratory: Annotated[Path, typer.Argument(help="Unconstrained evaluation record.")],
    production: Annotated[Path, typer.Argument(help="Production-constrained record.")],
    metric: Annotated[str, typer.Option(help="Metric name present in both records.")],
    deltas: Annotated[
        Path | None,
        typer.Option(help="JSON array of per-item differences (positive = production worse)."),
    ] = None,
) -> None:
    """Compute the Production Evaluation Gap for one metric."""
    paired: list[float] | None = None
    if deltas is not None:
        loaded = io.load_json(deltas)
        if not isinstance(loaded, list):
            raise typer.BadParameter("deltas file must contain a JSON array of numbers")
        paired = [float(x) for x in loaded]

    result = compute_peg(
        io.load_evaluation(laboratory),
        io.load_evaluation(production),
        metric,
        paired_deltas=paired,
    )
    typer.echo(result.summary)
    for warning in result.warnings:
        typer.echo(f"  ! {warning}")
    if not result.computable:
        raise typer.Exit(code=2)


@app.command()
def failures(
    path: Annotated[Path, typer.Argument(help="Path to failure records JSON.")],
) -> None:
    """Build the Failure Exposure Profile and determine MCEF."""
    records = io.load_failures(path)
    profile = build_profile(records)
    typer.echo(markdown.render_failure_profile(profile))
    typer.echo("")
    typer.echo(determine_mcef(records).summary)


@app.command()
def report(
    claims: Annotated[Path, typer.Argument(help="Path to the claim register JSON.")],
    assessments: Annotated[Path, typer.Argument(help="Path to claim assessment JSON.")],
    failures_path: Annotated[
        Path | None, typer.Option("--failures", help="Path to failure records JSON.")
    ] = None,
    record: Annotated[
        Path | None, typer.Option("--record", help="Evaluation record to validate.")
    ] = None,
    title: Annotated[str, typer.Option(help="Report title.")] = "Evaluation Assurance Summary",
    out: Annotated[Path | None, typer.Option(help="Write Markdown to this path.")] = None,
) -> None:
    """Render a Markdown assurance summary from the registers."""
    claim_list = io.load_claims(claims)
    assessment_list = io.load_assessments(assessments)

    failure_records = io.load_failures(failures_path) if failures_path else []
    profile = build_profile(failure_records) if failure_records else None
    mcef = determine_mcef(failure_records) if failure_records else None
    findings = validate_record(io.load_evaluation(record)) if record else None

    text = markdown.render_report(
        title=title,
        claims=claim_list,
        assessments=assessment_list,
        findings=findings,
        profile=profile,
        mcef=mcef,
        coverage=compute_coverage(claim_list, assessment_list),
    )

    if out is not None:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text + "\n", encoding="utf-8")
        typer.echo(f"Wrote {out}")
    else:
        typer.echo(text)


def main() -> None:
    app()


if __name__ == "__main__":
    main()

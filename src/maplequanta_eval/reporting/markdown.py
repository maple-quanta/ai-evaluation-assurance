"""Markdown rendering of MQ-EVA outputs.

Rendering enforces two reporting rules mechanically rather than by convention:
the scorecard has no total row, and every dimension rating is printed with the
evidence grade behind it.
"""

from __future__ import annotations

from maplequanta_eval.confidence import derive_confidence
from maplequanta_eval.coverage import CoverageResult
from maplequanta_eval.exposure import FailureProfileRow, McefResult
from maplequanta_eval.gap import PegResult
from maplequanta_eval.models.claim import Claim, ClaimAssessment
from maplequanta_eval.models.common import DIMENSION_NAMES, Dimension
from maplequanta_eval.validate import Finding

_RATING_LABEL = {
    "strong": "Strong",
    "adequate": "Adequate",
    "limited": "Limited",
    "weak": "Weak",
    "critical_concern": "**Critical Concern**",
}

_FINDING_LABEL = {
    "substantiated": "Substantiated",
    "partially_substantiated": "Partially Substantiated",
    "unsupported": "Unsupported",
    "contradicted": "Contradicted",
    "not_assessed": "Not assessed",
}


def render_scorecard(assessment: ClaimAssessment) -> str:
    """Render the seven-dimension scorecard.

    There is no total row. The absence of a bottom line is the design: a
    composite would allow a strength on one dimension to conceal a fatal
    weakness on another.
    """
    lines = [
        "| Dimension | Rating | Evidence | Key finding |",
        "| --- | --- | --- | --- |",
    ]
    by_dim = {d.dimension: d for d in assessment.dimensions}
    for dim in Dimension:
        entry = by_dim.get(dim)
        if entry is None:
            lines.append(
                f"| {dim.value} {DIMENSION_NAMES[dim]} | _not assessed_ | — | — |"
            )
            continue
        lines.append(
            f"| {dim.value} {DIMENSION_NAMES[dim]} "
            f"| {_RATING_LABEL[entry.rating.value]} "
            f"| {entry.evidence_grade.value} "
            f"| {entry.key_finding} |"
        )
    return "\n".join(lines)


def render_claim_register(
    claims: list[Claim], assessments: list[ClaimAssessment]
) -> str:
    by_claim = {a.claim_id: a for a in assessments}
    lines = [
        "| Claim | Source | Material | Finding | ECL |",
        "| --- | --- | --- | --- | --- |",
    ]
    for claim in claims:
        a = by_claim.get(claim.id)
        if a is None:
            finding, ecl = "Not assessed", "—"
        else:
            finding = _FINDING_LABEL[a.finding.value]
            level = a.confidence or derive_confidence(a).level
            ecl = level.value
        text = claim.text.replace("|", "\\|")
        lines.append(
            f"| **{claim.id}** — {text} | {claim.source} "
            f"| {'Yes' if claim.material else 'No'} | {finding} | {ecl} |"
        )
    return "\n".join(lines)


def render_failure_profile(rows: list[FailureProfileRow]) -> str:
    lines = [
        "| ID | Failure mode | Status | Frequency | Band | Severity | Detectability | Reversibility |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        flag = " ⚑" if r.governance_flag else ""
        status = r.status.value.replace("_", " ")
        lines.append(
            f"| {r.id}{flag} | {r.description} | {status} | {r.rate_display} "
            f"| {r.band} | {r.severity.value} | {r.detectability.value} "
            f"| {r.reversibility.value} |"
        )
    flagged = [r for r in rows if r.governance_flag]
    if flagged:
        lines.append("")
        lines.append(
            "⚑ Severe or major, hard to detect, and hard to reverse — the "
            "combination an aggregate accuracy figure cannot express."
        )
    return "\n".join(lines)


def render_findings(findings: list[Finding]) -> str:
    if not findings:
        return "_No disclosure gaps or integrity defects identified._"
    lines = ["| Level | Dimension | Field | Finding |", "| --- | --- | --- | --- |"]
    for f in findings:
        dim = f.dimension.value if f.dimension else "—"
        level = (
            f"**{f.level.value.upper()}**"
            if f.level.value == "critical"
            else f.level.value
        )
        lines.append(f"| {level} | {dim} | `{f.field}` | {f.message} |")
    return "\n".join(lines)


def render_confidence(assessment: ClaimAssessment) -> str:
    result = derive_confidence(assessment)
    lines = [f"**Evaluation Confidence Level: {result.level.value}**", ""]
    lines.extend(f"- {line}" for line in result.rationale)
    return "\n".join(lines)


def render_peg(peg: PegResult) -> str:
    lines = [f"**{peg.summary}**"]
    if peg.computable and peg.relative_gap is not None:
        lines.append("")
        lines.append(
            f"Relative gap: {peg.relative_gap:.1%} of the laboratory figure "
            "(reported alongside the absolute gap, never instead of it)."
        )
    if peg.warnings:
        lines.append("")
        lines.extend(f"- ⚠ {w}" for w in peg.warnings)
    return "\n".join(lines)


def render_report(
    *,
    title: str,
    claims: list[Claim],
    assessments: list[ClaimAssessment],
    findings: list[Finding] | None = None,
    profile: list[FailureProfileRow] | None = None,
    mcef: McefResult | None = None,
    coverage: CoverageResult | None = None,
    pegs: list[PegResult] | None = None,
) -> str:
    """Render a complete Markdown assurance summary."""
    parts: list[str] = [f"# {title}", ""]

    parts += ["## Claim register", "", render_claim_register(claims, assessments), ""]

    if coverage is not None:
        parts += [
            "## Evidence Coverage",
            "",
            coverage.summary + ".",
            "",
            "_Coverage measures the availability of examinable evidence, not "
            "whether the claims held._",
            "",
        ]

    for assessment in assessments:
        claim = next((c for c in claims if c.id == assessment.claim_id), None)
        heading = f"## {assessment.claim_id}"
        if claim is not None:
            heading += f" — {claim.text}"
        parts += [heading, "", render_scorecard(assessment), ""]
        parts += [render_confidence(assessment), ""]
        if assessment.finding_rationale:
            parts += [f"**Finding rationale.** {assessment.finding_rationale}", ""]
        if assessment.narrowed_claim:
            parts += [
                f"**Supported in the narrower form:** {assessment.narrowed_claim}",
                "",
            ]

    if pegs:
        parts += ["## Production Evaluation Gap", ""]
        for peg in pegs:
            parts += [render_peg(peg), ""]

    if profile:
        parts += ["## Failure Exposure Profile", "", render_failure_profile(profile), ""]

    if mcef is not None:
        parts += ["## Maximum Credible Evaluation Failure", "", mcef.summary, ""]

    if findings:
        parts += ["## Disclosure and integrity findings", "", render_findings(findings), ""]

    parts += [
        "---",
        "",
        "_This is an independent assurance assessment, not a certification. "
        "Maple Quanta Inc. is not an accredited certification body. Conclusions "
        "apply to the system version, configuration, environment, and controls "
        "assessed, and are invalidated by material change to any of them._",
    ]
    return "\n".join(parts)

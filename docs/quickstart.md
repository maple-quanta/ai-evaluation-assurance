# Quickstart

## Install

```bash
git clone <repository-url> && cd ai-evaluation-assurance
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Python 3.12+. Runtime dependencies: `pydantic`, `typer`. Nothing in this package makes a network call.

---

## The five commands

### `validate` — check a record for disclosure gaps and integrity defects

```bash
mq-eva validate examples/synthetic-procurement-agent/evaluation-vendor.json
mq-eva validate my-record.json --strict   # exit 1 if any critical finding
```

Findings come in three levels:

- **CRITICAL** — the conditions from `methodology/framework.md` §4 that produce a Critical Concern regardless of any strength elsewhere.
- **GAP** — something the disclosure guidance requires that the record does not state.
- **NOTE** — a condition an assessor should weigh.

A gap is **not** a schema error. Records are designed to represent under-documented evaluations, because that is the most common thing you will be handed.

### `confidence` — derive the ECL for each claim

```bash
mq-eva confidence assessments.json
mq-eva confidence assessments.json --write assessments-with-ecl.json
```

Prints the level, the governing evidence grade, and precisely which precondition capped it. Nothing is weighted and nothing is hidden — the output is the audit trail.

### `coverage` — Evidence Coverage over material claims

```bash
mq-eva coverage claims.json assessments.json
```

### `peg` — Production Evaluation Gap

```bash
mq-eva peg lab.json prod.json --metric extraction_accuracy --deltas deltas.json
```

Exits `2` and states the reason when the two records are not commensurable. That refusal is a feature: subtracting two numbers that do not measure the same thing produces something that looks like a finding and is not one.

`--deltas` takes a JSON array of per-item differences, oriented so positive means production is worse. Without it you get the gap but no interval — and a gap without an interval cannot support a comparison.

### `failures` — Failure Exposure Profile and MCEF

```bash
mq-eva failures failures.json
```

Wilson intervals are computed from occurrence and trial counts where an interval is not supplied. Rows are ordered by severity then detectability, and the ⚑ marks the severe / hard-to-detect / hard-to-reverse combination.

### `report` — full Markdown summary

```bash
mq-eva report claims.json assessments.json \
    --failures failures.json --record evaluation.json \
    --title "Vendor A — Evaluation Assurance Summary" \
    --out report.md
```

---

## Building the registers

Start from `templates/` and the worked example. Minimum viable set:

**`claims.json`** — one entry per claim, recorded **verbatim**, with `material` fixed before assessment.

```json
[{ "id": "CL-01", "text": "93% accuracy on procurement documents.",
   "source": "Vendor proposal s4.2", "material": true }]
```

**`assessments.json`** — one entry per claim. `confidence` is left `null`; it is derived, not asserted.

```json
[{ "claim_id": "CL-01",
   "dimensions": [{ "dimension": "D1", "rating": "adequate",
                    "evidence_grade": "E3", "key_finding": "..." }],
   "evidence_grades": ["E3", "E2"],
   "independence": "I2",
   "system_version_identified": true,
   "finding": "partially_substantiated",
   "narrowed_claim": "..." }]
```

`evidence_grades` lists the grade of **every element the finding depends on**. The weakest governs — assurance does not average.

**`failures.json`** — one entry per failure mode. Use `"status": "not_excluded"` for a mode that was never tested; it contributes to MCEF, because an untested mode is an open risk rather than a passed test.

---

## Using it as a library

```python
from maplequanta_eval import derive_confidence, compute_peg, determine_mcef
from maplequanta_eval import io

assessments = io.load_assessments("assessments.json")
for a in assessments:
    result = derive_confidence(a)
    print(a.claim_id, result.level.value, result.blockers)
```

---

## Regenerating the schemas

The Pydantic models are the source of truth.

```bash
python scripts/generate_schemas.py
```

`tests/test_examples_and_schemas.py` fails if the published schemas drift from the models.

---

## Handling sensitive records

- Reference evidence by **controlled location**; never embed credentials, keys, tokens, or personal data in a record.
- Set `redacted: true` where trace content was redacted, so a later reader knows the artifact is partial.
- Records are ordinary local JSON files — store them wherever your evaluation evidence is required to live. Nothing here moves them.

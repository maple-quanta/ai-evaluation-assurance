# Reporting Model

**MQ-EVA 1.0.0**

---

## 1. Deliverables

A standard engagement produces seven artifacts.

### 1.1 Executive Evaluation Assurance Report

15–30 pages depending on scope. Structure:

1. Executive conclusion and Assurance Statement
2. Scope, and what was explicitly out of scope
3. Claims assessed, with findings and ECL
4. Methodology and evidence standard applied
5. Evaluation Assurance Scorecard
6. High-risk findings and Critical Concerns
7. Production Evaluation Gap analysis
8. Failure Exposure Profile and MCEF
9. Evidence Coverage
10. Remediation roadmap
11. Limitations, uncertainty, and reassessment triggers
12. Evaluator independence declaration

The independence declaration is not an appendix item. It states Maple Quanta's independence position on the I0–I3 scale, who commissioned and paid for the work, what access was granted and refused, and whether any party held approval over scope or publication. An assurance provider that grades independence must state its own.

### 1.2 Evaluation Claim Register

| Claim | Source | Decision supported | Evidence offered | Evidence grade | MQ finding | ECL |
| --- | --- | --- | --- | --- | --- | --- |

Claims are recorded **verbatim**. Paraphrasing a claim during assessment is how a weak claim becomes a defensible one without anyone deciding to make it so.

### 1.3 Evaluation Evidence Register

Datasets, prompts and system instructions, traces, configurations, model versions, scoring scripts, reports, and evaluator records — each with identifier, type, controlled location, optional digest, collection metadata, claims supported, and evidence grade. Secrets are never embedded; sensitive material is referenced.

### 1.4 Production Evaluation Gap Analysis

Per claim: laboratory figure, production-constrained figure, PEG with paired interval or a stated non-computable reason, constraint attribution table, and the operational interpretation.

### 1.5 Failure Register

Per failure mode: description, observed frequency with interval, severity, detectability, reversibility, whether it was demonstrated or inferred, recovery behaviour, and operational implication. MCEF is stated with its status.

### 1.6 Remediation Roadmap

Prioritised into **Immediate**, **30 days**, **90 days**, and **Longer-term**. Every item names an owner, a target state, and the evidence that would close it — a remediation without a closure criterion cannot be verified as done.

Remediation in MQ-EVA is usually about **evidence**, not about the system. Typical items are: obtain per-trial traces; re-run with disclosed exclusions; construct a sealed evaluation set; measure under production constraints; test the untested severe failure mode. This distinguishes it from remediation in a containment or security engagement, where the fix is usually a control.

### 1.7 Executive Assurance Statement

A single paragraph suitable for a procurement record or board minute, in the form given in `workflow.md` Phase 8. It carries its scope and its expiry conditions in the same paragraph as its conclusion, so that it cannot be quoted without them.

---

## 2. Evaluation Assurance Scorecard

The executive-facing summary. One row per dimension, no total row.

| Dimension | Rating | Evidence | Key finding |
| --- | --- | --- | --- |
| D1 Construct Validity | Strong / Adequate / Limited / Weak / Critical Concern | E0–E4 | One sentence |
| D2 Evidence Integrity | | | |
| D3 Statistical Reliability | | | |
| D4 Production Realism | | | |
| D5 Failure Characterisation | | | |
| D6 Evaluation Independence | | | |
| D7 Evaluation Environment Integrity | | | |

Rules:

- **No total, no average, no colour-coded aggregate.** The absence of a bottom line is the design.
- Every rating carries an evidence grade. A rating without a grade states a conclusion without stating why it can be believed.
- The key finding is one sentence and names the specific defect or its absence — not "some limitations were identified".
- Critical Concerns are repeated in the executive conclusion. A reader who reads only page one must still encounter them.

---

## 3. Language rules

These exist because assurance language is routinely over-read, and the cost falls on the reader.

**Required distinctions:**

| Do not conflate | With |
| --- | --- |
| Unsupported (no evidence) | Contradicted (contrary evidence) |
| Assessment | Certification |
| Vendor statement | Independent evidence |
| Draft standard | Published standard |
| Not observed | Does not occur |
| Laboratory Capability | Operational Capability |

**Prohibited in an MQ-EVA report:**

- "certified", "accredited", "guaranteed", "proven safe", "compliant with ISO/IEC 42001" as a conclusion of this assessment;
- any composite MQ-EVA score;
- a conclusion about a configuration that was not assessed;
- percentages carrying more precision than the sample supports;
- passive constructions that hide who performed or funded an evaluation.

**Required whenever a claim is reported as supported:** the population it holds for, the conditions under which it was measured, and the uncertainty around it. A supported claim reported without these three is quotable out of context, and it will be.

---

## 4. Machine-readable output

Registers are maintained as structured records validated against the schemas in `../schemas/`:

- `evaluation-record.schema.json` — the evaluation and its conditions
- `evaluation-claim.schema.json` — a claim, its evidence, and its finding
- `failure-record.schema.json` — a failure mode on the four FEP axes

The `maplequanta_eval` package validates records, derives ECL, PEG, ERA, FEP, and Evidence Coverage deterministically from them, and renders Markdown reports. Every derivation is implemented as documented, testable code rather than assessor judgement applied silently — an assurance conclusion that cannot be recomputed from its inputs is not auditable.

All processing is local. No record is transmitted to any external service by the tooling.

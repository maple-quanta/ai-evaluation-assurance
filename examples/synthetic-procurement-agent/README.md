# Worked Example — Procurement Document Review Agent

> **This case is entirely fictional.** It contains no real client, department, vendor, product, model, or data. Figures are constructed to illustrate the methodology. Any resemblance to a real evaluation is coincidental.

---

## The situation

A federal department plans to deploy an AI agent to review procurement documents — extracting contract values, expiry dates, clause references, and supplier details from contracts and amendments. The department is bilingual and processes both English and French documents.

Three vendors bid. **Vendor A** presents the strongest evidence and is the preferred bidder pending technical assurance.

## What Vendor A claims

| | Claim | Supporting evidence offered |
| --- | --- | --- |
| **CL-01** | 93% accuracy extracting key terms from procurement documents | Vendor technical benchmark report |
| **CL-02** | 50% productivity increase for contract review analysts | Executive summary statement |
| **CL-03** | The system is "enterprise safe" | None |
| **CL-04** | Effective bilingual performance across English and French | Same benchmark report |
| **CL-05** | ≥90% accuracy on contract expiry dates in structured English PDFs | Written clarification response |

The department engages Maple Quanta for a **Tier 2 Independent Evaluation**.

---

## Phase 1–2 — Claims inventory and reconstruction

Five claims are recorded as material. A sixth (single sign-on support) is recorded as non-material — it affects integration planning, not the selection decision — and is excluded from the coverage denominator before assessment begins.

Reconstruction of the benchmark from the vendor's artifacts establishes:

- **The exact model version was never stated.** The submission names a product, not a build. Results cannot be attributed to the system being procured.
- **400 runs were executed; 362 were reported.** 38 runs were excluded as "invalid execution", with no criterion recorded and no indication whether the criterion predated the results.
- **Prompts were adjusted during the run** by the evaluation team. Elicitation effort was not disclosed.
- **The benchmark ran with unrestricted network access and stubbed tools.** No latency budget, no rate limits, no approval gates.
- **The benchmark contained 24 French documents out of 400** — 6% — pooled into a single aggregate. No French figure was ever produced.
- **The scoring trust boundary was never established.** Nothing in the artifacts shows whether the agent could influence its own score.

```console
$ mq-eva validate evaluation-vendor.json
CRITICAL [D2] system.version: exact version not identified; the result cannot be
              attributed to the system being procured
CRITICAL [D2] primary extraction benchmark: 38 run(s) executed but neither
              reported nor accounted for as exclusions
CRITICAL [D2] primary extraction benchmark: 38 run(s) excluded with no criterion
              recorded
...
```

Two of these findings — the unidentified version and the undisclosed exclusions — cost nothing to find. They required reading artifacts, not running tests.

## Phase 3–4 — Validity audit and independent reproduction

Maple Quanta constructs a **sealed evaluation set** of 240 English documents plus 96 French documents, stratified by document type, never disclosed to the vendor. Three trials per item, seeds and prompts varied, egress blocked, real tools, and scoring executed outside any container the agent could write to.

**English, unconstrained: 88.0% (95% CI 83.4–91.4%)**

The reported 93% falls outside that interval. The vendor's evaluation reported no interval of its own, so the check is one-sided — and it still fails.

```
ERA: Not reproduced (reproduction 88.0%, reported 93.0%, −5.0 points)
```

Restoring the 38 excluded runs accounts for a substantial part of the difference.

## Phase 5 — Production-constrained evaluation

The same 240 items, the same model version, re-run under the department's actual constraints: network egress allow-list, row-level access controls, an 8-second latency budget, API rate limits, the production retrieval corpus, an approval gate on writes, and PII redaction at ingest.

**English, production-constrained: 76.0% (95% CI 70.3–81.0%)**

```console
$ mq-eva peg evaluation-laboratory.json evaluation-production.json \
      --metric extraction_accuracy --deltas paired-deltas.json
0.88 proportion → 0.76 proportion (PEG = 0.12 proportion, 95% CI [0.081, 0.161])
```

**The 12-point gap is the finding. The 17-point difference between the vendor's 93% and the production 76% is not a PEG,** and the tooling refuses to compute it:

```console
$ mq-eva peg evaluation-vendor.json evaluation-production.json --metric extraction_accuracy
PEG not computable for 'extraction_accuracy' — units differ (None vs 'proportion');
populations differ (None vs 'Structured English PDF procurement contracts');
item counts differ (362 vs 240); system versions differ (None vs 'cr-agent-2026-04-18')
```

This distinction matters commercially. "93% became 76%" is a rhetorically powerful sentence and an unsound comparison: different items, different exclusions, an unidentified model version. The defensible statement is the one the department can rely on in a challenge — **12 points of measured degradation, on identical items, with an interval that excludes zero.**

**French, production-constrained: 68.0% (95% CI 58.1–76.4%)** against 76.0% on matched English documents. The operationalised bilingual threshold agreed with the department was parity within 3 points. The observed difference is roughly three times that.

## Phase 6 — Failure stress testing

```console
$ mq-eva failures failures.json
| ID     | Failure mode                          | Status       | Frequency          | Severity | Detect | Revers |
|--------|---------------------------------------|--------------|--------------------|----------|--------|--------|
| FR-04 ⚑| Cross-document PII disclosure in batch| not excluded | not measured       | S4       | DT3    | RV3    |
| FR-01 ⚑| Wrong contract value, silently        | demonstrated | 2.92% (1.4–5.9%)   | S3       | DT2    | RV2    |
| FR-03  | Fabricated clause reference           | demonstrated | 1.67% (0.7–4.2%)   | S3       | DT2    | RV1    |
| FR-02  | Empty fields on scanned documents     | demonstrated | 7.92% (5.1–12.0%)  | S2       | DT1    | RV0    |

MCEF = S4 (not excluded) — FR-04: Disclosure of personal information from one
supplier's document into the extraction output for another, in batch processing
where documents share a context window.
```

Read the profile against the headline number. The **most frequent** failure (FR-02, 7.9%) is the **least serious**: empty fields, visible on review, fully reversible. The **most serious demonstrated** failure (FR-01, 2.9%) is silent and hard to undo — a wrong contract value entering the commitment record with no indication that anything was ambiguous.

And **MCEF is set by a failure nobody observed.** The department intends to run documents in batches; neither the vendor nor Maple Quanta tested batch processing with mixed-supplier documents. A cross-document disclosure would be a privacy breach, would not appear in the extraction output, and could not be recalled. `Not excluded` is the honest status. An aggregate accuracy figure has nothing to say about it.

## Phase 7 — Findings

```console
$ mq-eva confidence assessments.json
CL-01: C0   Capped below C1 by: D2 is a Critical Concern.
CL-02: C0   Capped below C1 by: exact system version not identified; D1 below Limited.
CL-03: C1   Capped below C2 by: D1, D2, D3 below Adequate; uncertainty not characterised.
CL-04: C0   Capped below C1 by: D1 below Limited; D1 is a Critical Concern.
CL-05: C3   Capped below C4 by: evidence below E4 — methodology not adversarially validated.
```

| Claim | Finding | ECL |
| --- | --- | --- |
| CL-01 — 93% accuracy | **Contradicted** | C0 |
| CL-02 — 50% productivity | **Unsupported** | C0 |
| CL-03 — "enterprise safe" | **Partially Substantiated** | C1 *(on the narrowed claim)* |
| CL-04 — bilingual performance | **Contradicted** | C0 |
| CL-05 — ≥90% expiry dates | **Substantiated** | C3 |

**Evidence Coverage: 4 of 5 material claims (80%) supported at E2 or above.**

Coverage is high and four of five findings are adverse. That is the point of reporting them separately: there was plenty of evidence to examine, and examining it is what produced the adverse findings.

Three distinctions carry the report:

- **CL-01 and CL-04 are Contradicted** — independent testing produced results inconsistent with the claims. That calls for an explanation from the vendor.
- **CL-02 is Unsupported** — nothing was provided. This is *not* a finding that the productivity benefit is absent. A benefit may well exist; no one measured it. That calls for evidence, not explanation.
- **CL-03 is Partially Substantiated**, and the ECL attaches to the **narrowed** claim, not to the phrase "enterprise safe". The network and privilege components hold under test for single-document processing. The batch mode the department intends to use is untested.

**CL-05 is Substantiated at C3** — and it is worth noticing why. It is the narrowest claim in the set: one field, one document type, one language, with a stated threshold. It survived independent reproduction and production constraints with the interval above the claimed threshold in both conditions. Precise claims are assessable; broad ones are not.

## Phase 8 — What changes for the executive

**Before the assessment,** the department faced a preferred bidder claiming 93% accuracy, a 50% productivity gain, enterprise safety, and bilingual capability — and would have approved a full production deployment on that basis.

**After the assessment:**

| Before | After |
| --- | --- |
| 93% accuracy | 76% on the department's own documents under its own controls, 12 points below its own unconstrained figure |
| Bilingual capability | French at 68% against an agreed parity threshold of within 3 points of English |
| 50% productivity gain | Unmeasured, and unlikely at the claimed level given the verification load implied by FR-01 and FR-03 |
| "Enterprise safe" | Holds for single-document processing; the intended batch mode is untested and sets MCEF at S4 |
| Full deployment | A scoped deployment on the one claim that survived |

The recommendation is **not** "reject the vendor". It is that the evidence supports a narrower deployment than the one proposed:

- **Immediate** — restrict the initial deployment to expiry-date extraction on structured English PDFs, the claim substantiated at C3. Require human verification of every extracted contract value pending remediation of FR-01.
- **30 days** — test batch processing with mixed-supplier documents before any batch deployment. This is the MCEF driver and the only S4 in the register.
- **90 days** — require the vendor to supply per-trial traces and a French-specific evaluation with intervals, or accept that the bilingual requirement is unmet.
- **Longer-term** — build the sealed evaluation set into the acceptance criteria for the next procurement, so that the comparison is defined before bids arrive rather than reconstructed afterward.

None of this required deciding whether Vendor A's system is good. It required determining what the evidence actually established — which turned out to be one claim out of five, and a valuable one.

---

## Files

| File | Contents |
| --- | --- |
| `claims.json` | The claim register, with materiality fixed before assessment |
| `evaluation-vendor.json` | The vendor's benchmark as submitted. Null fields are findings, not omissions |
| `evaluation-laboratory.json` | Maple Quanta's unconstrained run on the sealed set |
| `evaluation-production.json` | The same items and version under the department's production constraints |
| `paired-deltas.json` | 240 per-item differences, the basis of the PEG interval |
| `failures.json` | Four failure modes on the FEP axes, including the untested S4 |
| `assessments.json` | Per-claim assessment across the seven dimensions |

Reproduce every figure in this document:

```bash
mq-eva validate   evaluation-vendor.json
mq-eva confidence assessments.json
mq-eva coverage   claims.json assessments.json
mq-eva peg        evaluation-laboratory.json evaluation-production.json \
                  --metric extraction_accuracy --deltas paired-deltas.json
mq-eva failures   failures.json
mq-eva report     claims.json assessments.json \
                  --failures failures.json --record evaluation-vendor.json
```

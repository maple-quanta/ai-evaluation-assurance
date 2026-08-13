# MQ-EVA — Maple Quanta Evaluation Assurance

**Version 1.0.0**

> A benchmark result is evidence only to the extent that the evaluation producing it is valid, reproducible, relevant to production, and independently interpretable.

MQ-EVA is a framework for answering one executive question about AI evidence:

**Does the evidence used to justify this AI system actually prove what the organisation or vendor claims it proves?**

It is a Maple Quanta technical assurance framework. It is **not** an international standard, a regulatory certification, legal advice, or an automated compliance determination. Maple Quanta Inc. is not an accredited certification body.

---

## The problem

Organisations select, approve, and deploy AI systems on the strength of benchmark scores, vendor evaluations, leaderboards, system cards, red-team reports, pilots, demonstrations, and productivity studies.

That evidence is frequently weaker than it appears — through benchmark contamination, training/test leakage, cherry-picked datasets, weak baselines, inappropriate metrics, saturation, reward hacking, undisclosed scaffolding, heavy prompt optimisation, evaluator conflicts of interest, insufficient sample sizes, single-run reporting, uncontrolled randomness, weak statistical analysis, production environments unlike test environments, absent security constraints, unrealistic tool availability, hidden human intervention, selective reporting, ignored failure severity, model-version drift, and incomplete documentation.

MQ-EVA assesses the **evidence**, not the marketing.

## What MQ-EVA assesses

The unit of assessment is a **claim**, together with the evidence offered for it and the decision it supports — not "the model" and not "the vendor's report".

Seven dimensions, reported separately. There is no composite score.

| | Dimension | The question |
| --- | --- | --- |
| **D1** | Construct Validity | Does the evaluation measure the capability it claims to measure? |
| **D2** | Evidence Integrity | Is the reported result a faithful record of what actually happened? |
| **D3** | Statistical Reliability | Would the result survive repetition? |
| **D4** | Production Realism | Does the evaluation represent the environment in which the system will operate? |
| **D5** | Failure Characterisation | How does the system fail, not merely how often does it succeed? |
| **D6** | Evaluation Independence | Who designed, conducted, interpreted, and approved the evaluation? |
| **D7** | Evaluation Environment Integrity | Was the environment that produced the result itself trustworthy? |

Each dimension is rated **Strong / Adequate / Limited / Weak / Critical Concern**, always with the evidence grade behind it.

## Evidence hierarchy

| Grade | Name | Meaning |
| --- | --- | --- |
| **E0** | Assertion | Stated, with no supporting artifact |
| **E1** | Documentation | A written description of method or result exists |
| **E2** | Artifact | Traces, datasets, configurations, and scoring code exist and were inspected |
| **E3** | Reproduced | Independently re-executed with a consistent result |
| **E4** | Adversarially Validated | The methodology itself was challenged and survived |

**A finding's grade is its weakest link.** Assurance does not average.

## Metrics

| Metric | What it answers |
| --- | --- |
| **ECL** — Evaluation Confidence Level | How strongly does the evidence support this claim? `C0` Unsubstantiated → `C4` Robustly Verified, assigned per claim by an explicit floor rule |
| **PEG** — Production Evaluation Gap | How much performance survives real operating constraints? Computed only when five commensurability preconditions hold |
| **ERA** — Evaluation Reproduction Agreement | Did independent re-execution produce the same answer? Categorical, never a percentage |
| **FEP / MCEF** | How does it fail, and what is the worst credible case the evidence shows *or fails to exclude*? |
| **EC** — Evidence Coverage | How many material claims have examinable evidence behind them? Reported as `n of N` |

Deliberately excluded: any weighted composite, any "MQ-EVA score", and any product of ordinal codes. See [`methodology/metrics.md`](methodology/metrics.md) §6.

## Documentation

| Document | Contents |
| --- | --- |
| [`methodology/framework.md`](methodology/framework.md) | The seven dimensions, rating scale, and critical-concern rule |
| [`methodology/evidence-hierarchy.md`](methodology/evidence-hierarchy.md) | E0–E4, the weakest-link rule, and Evidence Coverage |
| [`methodology/metrics.md`](methodology/metrics.md) | ECL, PEG, ERA, FEP, MCEF, EC — with their preconditions |
| [`methodology/workflow.md`](methodology/workflow.md) | The eight-phase engagement |
| [`methodology/reporting.md`](methodology/reporting.md) | Deliverables, scorecard, and language rules |
| [`methodology/engagement-tiers.md`](methodology/engagement-tiers.md) | Three tiers and procurement-cycle placement |
| [`methodology/relationships.md`](methodology/relationships.md) | Boundaries with Containment Assurance and MQ-AICIR |
| [`methodology/research-assessment.md`](methodology/research-assessment.md) | Primary sources, classified by evidentiary weight, and the gap analysis |
| [`docs/ten-questions.md`](docs/ten-questions.md) | *10 Questions to Ask Before Trusting an AI Benchmark* |
| [`docs/quickstart.md`](docs/quickstart.md) | Using the tooling |

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Requires Python 3.12+. Runtime dependencies are `pydantic` and `typer`.

## Use

```bash
# Check an evaluation record for disclosure gaps and integrity defects
mq-eva validate examples/synthetic-procurement-agent/evaluation-laboratory.json

# Derive the Evaluation Confidence Level for each claim
mq-eva confidence examples/synthetic-procurement-agent/assessments.json

# Production Evaluation Gap between two commensurable records
mq-eva peg examples/synthetic-procurement-agent/evaluation-laboratory.json \
           examples/synthetic-procurement-agent/evaluation-production.json \
           --metric extraction_accuracy \
           --deltas examples/synthetic-procurement-agent/paired-deltas.json

# Failure Exposure Profile and MCEF
mq-eva failures examples/synthetic-procurement-agent/failures.json

# Full Markdown assurance summary
mq-eva report examples/synthetic-procurement-agent/claims.json \
              examples/synthetic-procurement-agent/assessments.json \
              --failures examples/synthetic-procurement-agent/failures.json \
              --record examples/synthetic-procurement-agent/evaluation-laboratory.json
```

## Worked example

[`examples/synthetic-procurement-agent/`](examples/synthetic-procurement-agent/) contains a complete synthetic case: a document-review agent whose vendor claims 93% accuracy, a 50% productivity increase, "enterprise safe" operation, and effective bilingual performance — and what independent assessment of that evidence finds.

**The example is entirely fictional.** It contains no real client, vendor, product, or data.

## Templates

[`templates/`](templates/) holds the [Evaluation Disclosure Sheet](templates/evaluation-disclosure.md) — a public, freely reusable instrument implementing the Canadian AI Safety Institute's evaluation-disclosure guidance — plus the claim, evidence, and failure registers and the executive scorecard.

## Security and privacy

Evaluation records routinely contain commercially sensitive and sometimes personal material. This tooling is:

- **local-first** — every command reads and writes local files only;
- **free of telemetry** — no analytics, no update check, no network call anywhere in the package;
- **explicit about secrets** — credentials and personal data are referenced by controlled location, never embedded in a record.

Nothing here transmits a record to an external service. See [`SECURITY.md`](SECURITY.md).

## Relationship to other Maple Quanta frameworks

- **Agentic AI Containment Assurance** asks whether a deployed agent can be prevented from causing unacceptable harm. MQ-EVA asks whether the evidence that it performs as claimed can be trusted. A capable system can pass one and fail the other.
- **MQ-AICIR** classifies AI incidents. An ordinary evaluation failure is *not* an AI incident; an evaluation that escapes its environment is. See [`methodology/relationships.md`](methodology/relationships.md).

> **Notation warning.** MQ-AICIR's `E0`–`E4` are *event states*. MQ-EVA's `E0`–`E4` are *evidence grades*. They share a letter and nothing else.

## Principles

1. A high benchmark score does not prove production reliability.
2. A vendor claim is not independent evidence.
3. An average score can hide a catastrophic failure.
4. Evaluation conditions are part of the result.
5. A system should be tested under the constraints in which it will actually operate.
6. Evaluation evidence should be reproducible, traceable, and proportional to the consequence of the decision it supports.
7. Absence of evidence is not evidence of absence.

> **The question is not simply whether the AI passed the test. The question is whether the test deserves to be trusted.**

## White paper and service

- White paper — [*Independent AI Evaluation Assurance: A Framework for Determining Whether AI Performance Claims Can Be Trusted*](https://maplequanta.ca/public/resources/maple-quanta-independent-ai-evaluation-assurance.pdf) (PDF)
- Executive guide — [*10 Questions to Ask Before Trusting an AI Benchmark*](https://maplequanta.ca/public/resources/maple-quanta-10-questions-ai-benchmark.pdf) (PDF)
- Service overview — [maplequanta.ca/ai-evaluation-assurance](https://maplequanta.ca/ai-evaluation-assurance/)

---

Maple Quanta Inc. · Ottawa, Canada · [maplequanta.ca](https://maplequanta.ca)

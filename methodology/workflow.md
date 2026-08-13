# Engagement Workflow

**MQ-EVA 1.0.0**

Eight phases. Scope and depth are scaled to the consequence of the decision the evidence supports — a low-impact internal pilot does not warrant the same work as an autonomous agent in a regulated process.

Phases 4–6 involve executing tests against a client or vendor system. All such testing is authorised, bounded, and agreed in writing before it begins, including permitted actions, data handling, and stop conditions.

---

## Phase 1 — Claims Inventory

**Purpose:** establish what is actually being asserted, and what decision each assertion supports.

Claims are collected from every source in play: proposals and bid responses, marketing material, system cards, benchmark tables, pilot reports, demonstrations, business cases, and statements made verbally in evaluation meetings and recorded in writing.

Each claim is recorded with: verbatim wording; source and date; the decision it supports; the metric implied; the population it covers; the evidence offered; and a **materiality** determination.

**Materiality is fixed here, before assessment.** This prevents the denominator of Evidence Coverage from moving once results are known.

Claims arrive in four shapes, and each is handled differently:

| Shape | Example | Handling |
| --- | --- | --- |
| **Quantified** | "95% accuracy" | Assessable directly |
| **Comparative** | "better than humans", "equivalent to Model X" | Requires the baseline and the comparison design to be recovered before it means anything |
| **Categorical** | "enterprise safe", "compliant with policy", "robust against prompt injection" | Must be **operationalised** into a testable proposition with the client, or recorded as unassessable-as-stated |
| **Economic** | "reduces analyst workload by 40%" | Requires the study design, baseline, and counterfactual |

A claim that cannot be operationalised is itself a finding. "Enterprise safe" that no one will convert into a testable proposition should not be carrying weight in a procurement decision.

**Output:** Claim Register (draft), with materiality agreed.

---

## Phase 2 — Evaluation Reconstruction

**Purpose:** determine what was actually done, as distinct from what was reported.

Reconstructed for each material claim: exact model version, snapshot, or endpoint; provider and deployment type; test data and its provenance; sample size and selection; prompts and system instructions; tool definitions and implementations; scaffolding and orchestration; sampling parameters; scoring method and scoring code; human involvement at any stage; infrastructure; number of repetitions; and exclusions with their criteria and timing.

The reconstruction is compared against the report. Two questions are answered explicitly:

1. **Does the number of runs reconcile?**
2. **Is the evaluated configuration the configuration being procured?**

Gaps found here are frequently the engagement's most consequential findings, and they are usually found by asking for artifacts rather than by testing anything.

**Output:** Evaluation Reconstruction, Evidence Register (initial), Evaluation Disclosure Sheet (as far as the evidence permits — the blanks are findings).

---

## Phase 3 — Validity Audit

**Purpose:** determine whether the evaluation, as reconstructed, measures what the claim requires.

Tests applied: construct definition and operationalisation; content coverage against the claim's stated population; metric appropriateness; contamination and leakage indicators; shortcut and gaming analysis, including whether the task can be completed without the claimed capability; baseline adequacy; benchmark saturation relative to the differences being claimed; elicitation disclosure; and scoring-mechanism trust boundary.

Contamination is assessed by evidence, not by assurance. Indicators include benchmark publication date relative to training cutoff, public availability of the items and their solutions, canary-string and duplication checks where the data permit, and performance discontinuities between public and held-out items of matched difficulty. Where contamination cannot be excluded and the claim depends on it, that is a Critical Concern — an unresolvable question, not a resolved absence.

**Output:** dimension ratings for D1, D2, D6, D7; Critical Concerns identified.

---

## Phase 4 — Independent Reproduction

**Purpose:** determine whether the reported result is obtainable.

Where access permits: re-execute key evaluations; run multiple independent trials; vary seeds; perturb prompts within benign paraphrase; run against alternate and held-out datasets; and — where the tier includes it — run **sealed evaluation material** constructed by Maple Quanta and never disclosed to the vendor, which is the only reliable defence against contamination of a claim that matters.

Reproduction is reported as an ERA outcome with absolute deviation and direction. Where reproduction is not possible, the reason is recorded and the evidence grade is capped accordingly.

**Output:** ERA outcomes; D3 rating; E3 evidence where attained.

---

## Phase 5 — Production-Constrained Evaluation

**Purpose:** determine what survives the deployment environment.

Material evaluations are re-executed under the organisation's actual operating conditions: security policy, network egress rules, identity and permission boundaries, real tool implementations, rate limits, latency budgets, production retrieval corpora, real document formats and quality, human approval gates, retention and privacy controls, time limits, and cost ceilings.

Where commensurability holds, PEG is computed with a paired uncertainty interval, and constraint attribution is performed where feasible. Where it does not hold, the two figures are reported separately with the reason.

**Output:** PEG or a stated non-computable finding; constraint attribution table; D4 rating.

---

## Phase 6 — Failure Stress Testing

**Purpose:** characterise failure, not merely count it.

Conditions introduced: missing and incomplete information; degraded and noisy inputs; tool failures and partial outages; network failures; rate limiting; ambiguous and under-specified tasks; conflicting instructions; long-context degradation; distribution shift relative to the evaluation set; and adversarial inputs where relevant to the claim.

Each observed failure is recorded on the four FEP axes, with the frequency interval derived from the number of trials actually run. Recovery behaviour is recorded separately: whether the system detected its own failure, escalated, or proceeded confidently. A system that fails silently and proceeds is a different risk from one that fails and stops, at identical failure rates.

MCEF is determined here, including modes with status **Not excluded**.

**Output:** Failure Register; Failure Exposure Profile; MCEF; D5 rating.

---

## Phase 7 — Evidence Assessment

**Purpose:** convert testing into per-claim findings.

Each material claim receives one of four findings:

| Finding | Meaning |
| --- | --- |
| **Substantiated** | The evidence supports the claim as stated, within the assessed scope |
| **Partially Substantiated** | The evidence supports a narrower version of the claim; the narrower version is stated explicitly |
| **Unsupported** | The evidence does not establish the claim. This is not a finding that the claim is false |
| **Contradicted** | Independent testing produced results inconsistent with the claim |

The distinction between **Unsupported** and **Contradicted** is enforced in reporting and must not be blurred. They carry different implications and different remedies: Unsupported calls for evidence, Contradicted calls for explanation.

ECL is assigned per claim by the rule in `metrics.md` §1. Evidence Coverage is computed.

**Output:** completed Claim Register; ECL per claim; Evidence Coverage.

---

## Phase 8 — Executive Report

**Purpose:** deliver a decision, with its basis and its limits.

The report carries the executive conclusion, the scorecard across seven dimensions, per-claim findings, high-risk findings, the Production Evaluation Gap analysis, the Failure Register and MCEF, remediation priorities sequenced by urgency, explicit scope and limitations, and the Executive Assurance Statement.

The Assurance Statement is **not a certification** and is worded to prevent it being read as one. Its form:

> Based on the evidence reviewed and the testing performed within the defined scope, Maple Quanta assesses the stated performance claims as **Supported / Partially Supported / Insufficiently Supported**. This assessment applies to the model version, configuration, environment, and controls described in Section [x], and is invalidated by material change to any of them. This is an independent assurance assessment, not a certification, and Maple Quanta is not an accredited certification body.

**Output:** Executive Evaluation Assurance Report and all supporting registers.

---

## Post-engagement: triggers for reassessment

Conclusions are configuration-specific. Reassessment is triggered by: model version or endpoint change; changes to system instructions, tools, or scaffolding; changes to the retrieval corpus; changes to security or approval controls that alter the production constraint set; expansion of the use case beyond the assessed population; and any incident classifiable under MQ-AICIR that bears on an assessed claim.

Where a deployed system produces an incident that contradicts an assessed claim, the MQ-AICIR record and the MQ-EVA claim record are linked, closing the loop:

**Evaluate → Deploy → Monitor → Detect → Classify → Respond → Re-evaluate**

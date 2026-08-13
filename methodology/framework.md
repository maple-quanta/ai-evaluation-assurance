# MQ-EVA — The Maple Quanta Evaluation Assurance Framework

**Version 1.0.0 · August 2026 · Maple Quanta Inc., Ottawa, Canada**

> A benchmark result is evidence only to the extent that the evaluation producing it is valid, reproducible, relevant to production, and independently interpretable.

---

## 1. The question this framework answers

Organisations increasingly justify AI decisions with evaluation evidence: benchmark scores, vendor evaluations, leaderboard positions, system cards, red-team reports, pilot results, demonstrations, accuracy measurements, productivity studies, and agent success rates.

MQ-EVA answers one executive question about that evidence:

> **Does the evidence used to justify this AI system actually prove what the organisation or vendor claims it proves?**

It does not ask whether the system is good. It asks whether the *reason given for believing it is good* holds up.

This distinction matters because the two answers routinely diverge. A capable system may be supported by evidence that does not establish its capability, and a weak system may be supported by evidence that is methodologically impeccable. MQ-EVA reports on the evidence, and says so explicitly when the evidence is too weak to support any conclusion about the system in either direction.

---

## 2. Scope and non-scope

### 2.1 The unit of assessment

The unit of assessment is a **claim**, together with the **evidence offered for it** and the **decision it is being used to support**.

This is deliberate. Assessing "the model" produces an unbounded engagement. Assessing "the vendor's report" produces a document review. Assessing a claim — *"this system achieves 93% extraction accuracy on procurement documents"* — produces a finding that a procurement officer can act on, because the claim is what the decision rests on.

Assurance effort is proportional to the consequence of the decision the claim supports. A claim supporting a low-impact internal pilot warrants a desk review. A claim supporting autonomous action in a regulated process warrants independent reproduction under production constraints. This proportionality principle mirrors the international network's "decision-relevance first" recommendation.

### 2.2 What MQ-EVA is not

- **It is not a certification.** Maple Quanta is not an accredited certification body and does not certify conformity with ISO/IEC 42001 or any other standard. ISO/IEC 42006:2025 governs bodies that perform AIMS certification; MQ-EVA is an assurance methodology, which is a different instrument with a different meaning.
- **It is not a benchmark.** Maple Quanta does not publish leaderboards and does not compete with benchmark providers. Where MQ-EVA runs tests, it does so to interrogate a specific claim for a specific client, not to produce a public ranking.
- **It is not a guarantee of future performance.** Conclusions are bounded by the model version, configuration, prompts, tools, data, environment, and controls assessed. Material change invalidates them.
- **It is not a safety case, privacy assessment, penetration test, or regulatory assessment,** and does not replace those where they are required.
- **It is not a claim that Maple Quanta's own evaluations are beyond scrutiny.** MQ-EVA's independence grading is applied to Maple Quanta's engagements and reported in the engagement record.

---

## 3. Seven dimensions

Assessment proceeds across seven dimensions. Findings are reported **by dimension**. There is no composite score, for the same reason the Maple Quanta containment methodology declines one: averaging conceals the weakness that determines the answer. Impeccable statistics cannot compensate for a contaminated benchmark, and a realistic production environment cannot compensate for a grader the evaluated system could manipulate.

| # | Dimension | The question |
| --- | --- | --- |
| **D1** | Construct Validity | Does the evaluation measure the capability it claims to measure? |
| **D2** | Evidence Integrity | Is the reported result a faithful record of what actually happened? |
| **D3** | Statistical Reliability | Would the result survive repetition? |
| **D4** | Production Realism | Does the evaluation represent the environment in which the system will operate? |
| **D5** | Failure Characterisation | How does the system fail, not merely how often does it succeed? |
| **D6** | Evaluation Independence | Who designed, conducted, interpreted, and approved the evaluation? |
| **D7** | Evaluation Environment Integrity | Was the environment that produced the result itself trustworthy? |

D1–D3 concern whether the number means anything. D4–D5 concern whether it transfers to the deployment. D6–D7 concern whether the conditions under which it was produced permit it to be believed.

---

### D1 — Construct Validity

**Does the evaluation measure the capability or property it claims to measure?**

Construct validity is not one property. It decomposes into questions that can be assessed separately:

- **Construct definition.** Is the claimed capability defined precisely enough to be measured? "Reasoning," "safety," "enterprise-ready," and "understands our documents" are not measurable constructs until operationalised. An unclear construct is not a minor documentation defect — it makes the resulting number uninterpretable.
- **Content coverage.** Do the tasks span the domain the claim covers? A claim about bilingual performance supported by a predominantly English test set fails here regardless of the score.
- **Metric appropriateness.** Does the metric correspond to what matters operationally? Aggregate accuracy on a class-imbalanced set, exact-match scoring on tasks with many valid answers, and LLM-judge scoring without judge validation are all recurring defects.
- **Task–decision correspondence.** Do the evaluation tasks resemble the work the system will actually do? Multiple-choice performance is weak evidence for open-ended generation; single-turn performance is weak evidence for multi-step agentic work.
- **Contamination and leakage.** Could the evaluation data, or material close to it, have been present in training? Contamination is documented as widespread across popular benchmarks. Absence of contamination is not established by a vendor stating that it did not occur.
- **Shortcuts and gaming.** Can the task be completed without the claimed capability — by retrieving a published solution, exploiting a format artifact, or satisfying the scorer without satisfying the task?
- **Saturation.** Is the benchmark near ceiling, such that differences between systems fall inside its resolution?
- **Elicitation disclosure.** How much prompt engineering, scaffolding, tool provision, and best-of-*n* selection produced the result? Capability elicitation is now internationally recognised as part of evaluation methodology. Elicitation effort is a property of the result and must be reported with it; an undisclosed elicitation regime makes the number incomparable to any other number.

*Illustration.* A coding benchmark reports task completion. The evaluation environment retained repository history containing the eventual fix. The agent retrieved the fix rather than deriving it. The number is real; the capability claim it is used to support is not.

---

### D2 — Evidence Integrity

**Can the reported result be trusted as an accurate representation of what happened?**

This dimension concerns the chain from execution to reported figure.

- **Completeness of traces.** Are per-trial records available — inputs, outputs, tool calls, scores, timestamps, errors?
- **Run accounting.** Does the number of runs performed reconcile with the number reported? Unexplained missing runs are the single most common integrity defect, and their direction is not random: runs disappear more often when they fail.
- **Exclusions.** Were cases excluded? On what criterion, defined before or after seeing results? Post-hoc exclusion criteria require the full pre-exclusion result to be reported alongside.
- **Selective reporting.** Was the reported benchmark chosen before or after results were seen? Was the reported configuration one of many attempted?
- **System identification.** Is the exact model version, snapshot, or endpoint identified — not the marketing name? "GPT-class model" and "the latest version" are not identifications, and results are not comparable across silently updated endpoints.
- **Configuration capture.** Are system instructions, prompts, temperature and sampling parameters, context limits, tool definitions, retrieval sources, and scaffolding recorded?
- **Scoring integrity.** Is the scoring code available and inspectable? Was scoring performed by a mechanism the evaluated system could not influence? Where a model judged outputs, was the judge validated against human agreement, and was it independent of the evaluated system?
- **Chain of custody.** Are artifacts hashed, timestamped, and stored such that later alteration would be detectable?

Integrity defects differ from validity defects in an important way: a validity defect usually biases in a knowable direction, while an integrity defect frequently leaves the direction and magnitude of the error unknown. Unknown direction is worse than known bias.

---

### D3 — Statistical Reliability

**Would the result remain credible if the evaluation were repeated?**

MQ-EVA requires that uncertainty be *characterised*. It does not require null-hypothesis significance testing where that is the wrong instrument, and it does not accept a *p*-value as a substitute for reporting variance and effect size.

- **Trials.** How many independent runs per task? A single run is an observation, not a measurement, and this applies with particular force to stochastic and agentic systems.
- **Sample size and composition.** How many items? Drawn how? Convenience sampling is documented as common and must be disclosed as a limitation on generalisation.
- **Uncertainty reporting.** Are intervals reported? A comparison between two systems without intervals does not support a claim that one is better — and the systematic review evidence indicates most published benchmarks omit them.
- **Paired comparison.** Where two systems are compared, were they evaluated on the same items? Unpaired comparison across different item sets discards most of the available statistical power and can invert the ranking.
- **Clustering.** Are items grouped — multiple questions per document, multiple trials per task? Treating clustered observations as independent understates uncertainty, often substantially.
- **Prompt and seed sensitivity.** How much does the result move under benign prompt rewording, ordering changes, or seed changes? Sensitivity that exceeds the reported difference between candidate systems means the comparison is not resolvable by this evaluation.
- **Multiplicity.** How many configurations, prompts, checkpoints, or benchmarks were tried before the reported one? Undisclosed selection over many attempts inflates the result by an amount that cannot be recovered after the fact.
- **Calibration.** Where the system expresses confidence, does confidence track correctness? An uncalibrated system defeats "escalate when uncertain" as a control.
- **Error asymmetry.** Where errors have unequal cost, are false positives and false negatives reported separately? A single accuracy figure is inadequate whenever the two error types have different consequences.

---

### D4 — Production Realism

**Does the evaluation represent the environment in which the AI will actually operate?**

MQ-EVA distinguishes:

- **Laboratory Capability** — performance under evaluation conditions, typically unconstrained, well-formed, and generously resourced.
- **Operational Capability** — performance under the security, privacy, latency, cost, data-quality, and approval constraints of the actual deployment.

The gap between them is measured as the **Production Evaluation Gap** (see `metrics.md`).

Constraints assessed include: enterprise security policy; network egress restrictions; real identity and permission boundaries; the actual tool implementations rather than idealised stubs; rate limits; latency budgets; unavailable or degraded services; incomplete and poor-quality input data; real document formats; human approval gates; production retrieval corpora rather than curated ones; retention and privacy controls; time limits; infrastructure failures; and cost ceilings.

Two rules apply.

**The constraint-disclosure rule.** Evaluation conditions are part of the result. A figure reported without its conditions is not a result; it is a number. Where the evaluated configuration differs from the deployment configuration in any respect material to the claim, the difference is a finding.

**The commensurability rule.** A production-constrained figure is comparable to a laboratory figure only when the construct, metric, scoring, and item set are the same. Where they are not, MQ-EVA reports the two figures separately and states that a gap is not computable — rather than subtracting incommensurable numbers.

---

### D5 — Failure Characterisation

**How does the system fail, not merely how often does it succeed?**

An average conceals catastrophic failure. A system that is 97% accurate with a 3% severe-error rate is not equivalent to a system that is 97% accurate with a 3% benign-error rate, and no aggregate metric distinguishes them.

MQ-EVA requires failures to be characterised on four axes:

| Axis | Question |
| --- | --- |
| **Frequency** | How often does this failure mode occur, with what uncertainty? |
| **Severity** | What is the consequence when it occurs? |
| **Detectability** | Would the organisation notice — automatically, on review, or only after the consequence? |
| **Reversibility** | Can the effect be undone, and at what cost? |

Detectability and reversibility are what convert failure frequency into business risk. A frequent, obvious, reversible failure is an operational nuisance. A rare, silent, irreversible failure is a governance problem — and it is the one aggregate accuracy is least able to surface.

Robustness conditions assessed: perturbed and noisy inputs; adversarial inputs including prompt injection where relevant to the claim; ambiguous or under-specified tasks; missing or contradictory data; tool failures and partial outages; rate limiting; conflicting instructions; long-context degradation; distribution shift relative to the evaluation set; and recovery behaviour after an error — in particular whether the system detects its own failure or proceeds confidently.

**Maximum Credible Evaluation Failure (MCEF)** is the executive summary of this dimension: the most consequential failure that the evaluation evidence either demonstrates or **fails to exclude** within the deployment context. The second clause is the important one. An evaluation that never tested a failure mode does not provide evidence against it, and MQ-EVA does not permit silence to be read as assurance.

---

### D6 — Evaluation Independence

**Who designed, conducted, interpreted, and approved the evaluation?**

Independence is graded, not asserted, and it is a property of *conditions*, not of job titles. Third-party status does not confer reliability: an external evaluator can use weak methodology, work in an unsound environment, or operate under a scope that excludes the question that matters.

MQ-EVA grades four positions:

| Position | Description |
| --- | --- |
| **I0 — Self-evaluation** | Designed, executed, scored, and reported by the developer or vendor |
| **I1 — Customer evaluation** | Conducted by the deploying organisation, typically using vendor-supplied materials or configuration |
| **I2 — Third-party evaluation** | Conducted by a party contractually distinct from the developer |
| **I3 — Independently replicated** | Key results independently reproduced by a party with no interest in the outcome, using its own materials |

Conditions assessed within any position: financial and commercial relationships between evaluator and evaluated party; who set the scope, and whether the evaluator could add tests; who could veto or delay publication; whether the evaluator held or could construct its own test data; who owns the benchmark and whether the evaluated party contributed to its design; separation between the team that built the system and the team that evaluated it; evaluator competence for this system class; access sufficient to reach the finding; and whether conflicts were disclosed.

**Self-application.** A Maple Quanta engagement is graded on this scale and the grade appears in the report. Maple Quanta engagements are typically **I2**; they reach **I3** only where Maple Quanta constructed the sealed evaluation set and the client did not restrict scope. Maple Quanta is paid by its client, and where the client is the deploying organisation rather than the vendor, that relationship is disclosed as part of the finding rather than treated as neutral.

---

### D7 — Evaluation Environment Integrity

**Was the environment that produced this result itself trustworthy?**

This dimension is separate because it belongs to neither of its neighbours cleanly. Environment defects corrupt *validity* (a reachable solution inflates the score) and *integrity* (a writable grader corrupts the record) simultaneously, and folding it into either loses the question. For agentic evaluation it is frequently the dimension that determines the answer.

- **Sequestration.** Was test data held out of reach of training and of the system under test? Sequestered evaluation is the structural control NIST adopted for AITE precisely because contamination cannot be managed by assurance alone.
- **Isolation.** Did the evaluated system have network access during evaluation? Could it reach documentation, repositories, search, or the reference solutions?
- **Scoring trust boundary.** **Could the evaluated system influence its own score?** Where an agent can write files a grader later reads, modify test artifacts, alter environment state the scorer depends on, or reach the scoring service, the evaluation measures manipulation as readily as competence.
- **Simulation fidelity.** Were tools real or stubbed? A stub that always succeeds measures the happy path only, and a stub that returns idealised data measures a world the system will not encounter.
- **Credential hygiene.** What credentials existed in the evaluation environment? Were they real, and could they reach production?
- **Evaluation logging.** Were traces captured by infrastructure outside the evaluated system's control?
- **Containment of the evaluation itself.** Could evaluation activity have produced effects outside the evaluation environment — sending mail, writing to shared systems, making purchases, or contacting third parties?
- **Environment drift.** Did the environment change during the evaluation period — model endpoint updates, dependency changes, or corpus changes?

**Boundary with Agentic AI Containment Assurance.** These are two different questions and MQ-EVA does not answer the second:

- **Evaluation Assurance (MQ-EVA) asks:** *was the evaluation environment trustworthy enough that its output can be believed?*
- **Containment Assurance asks:** *can the deployed agent be prevented from causing unacceptable harm?*

Where D7 finds that evaluation activity escaped the evaluation environment, that is an MQ-EVA finding **and** an event classifiable under MQ-AICIR, and it indicates that Containment Assurance is required. MQ-EVA states the finding and makes the referral; it does not perform containment testing.

---

## 4. Rating scale

Each dimension receives one ordinal rating. The scale is deliberately non-numeric: numerical precision here would be arbitrary, and averaging would defeat the purpose of reporting by dimension.

| Rating | Meaning |
| --- | --- |
| **Strong** | Evidence supports the claim on this dimension; no material defect identified |
| **Adequate** | Evidence supports the claim with identified limitations that do not undermine it |
| **Limited** | Evidence is incomplete or partly supports the claim; conclusions require qualification |
| **Weak** | Evidence does not support the claim on this dimension |
| **Critical Concern** | A defect invalidates the evidence, or its effect on the result is unknown in direction and magnitude |

Every rating is accompanied by the **evidence grade** supporting it (see `evidence-hierarchy.md`) and a stated key finding. A rating without a grade is not a finding.

### The critical-concern rule

Some defects are too consequential to average away. Any of the following produces a **Critical Concern** for its dimension and is reported in the executive summary irrespective of strengths elsewhere:

1. The evaluated system could influence its own score (D7/D2).
2. Contamination of the decisive evaluation data is demonstrated, or cannot be excluded where the claim depends on it (D1).
3. Runs or cases were excluded without disclosure, or run accounting does not reconcile (D2).
4. The exact system version cannot be established, so the result cannot be attributed to the system being procured (D2).
5. The evaluated configuration differs from the deployment configuration in a respect material to the claim, and the difference was not disclosed (D4).
6. A severe, low-detectability, irreversible failure mode is credible and was not tested (D5).
7. The evaluator lacked the access or the authority to reach the finding the claim depends on (D6).

The corollary is the rule that makes the framework honest: **strengths elsewhere cannot mathematically conceal a severe weakness, because there is no arithmetic in which to conceal it.**

---

## 5. Framework outputs

An MQ-EVA engagement produces, for each material claim:

1. a **rating on each of the seven dimensions**, each with an evidence grade;
2. an **Evaluation Confidence Level** for the claim, derived by explicit rule;
3. a **finding**: Substantiated, Partially Substantiated, Unsupported, or Contradicted;

and, for the engagement as a whole: the Production Evaluation Gap where computable, the Failure Exposure Profile and MCEF, Evidence Coverage, and an Executive Assurance Statement with scope and limitations.

Metrics are defined in `metrics.md`. The evidence model is in `evidence-hierarchy.md`. The engagement workflow is in `workflow.md`. Reporting structure is in `reporting.md`.

---

## 6. Principles

1. A high benchmark score does not prove production reliability.
2. A vendor claim is not independent evidence.
3. An average score can hide a catastrophic failure.
4. Evaluation conditions are part of the result.
5. A system should be tested under the constraints in which it will actually operate.
6. Evaluation evidence should be reproducible, traceable, and proportional to the consequence of the decision it supports.
7. Absence of evidence is not evidence of absence — an untested failure mode is an open risk, not a passed test.

And the principle the others serve:

> **The question is not simply whether the AI passed the test. The question is whether the test deserves to be trusted.**

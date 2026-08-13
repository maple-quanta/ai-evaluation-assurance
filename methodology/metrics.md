# MQ-EVA Metrics

**Version 1.0.0**

Five measures. Each exists because it changes a decision; each is defined so that two competent assessors given the same inputs produce the same output.

**There is no composite MQ-EVA score.** No weighted index is published, and none should be constructed from these measures. A single number would have to assign weights that cannot be justified from evidence, and its only function would be to allow a strength on one dimension to conceal a fatal weakness on another. Where a client requires a single line for a governance record, that line is the **Evaluation Confidence Level for the specific claim**, which is derived by rule and carries its scope with it.

---

## 1. Evaluation Confidence Level (ECL)

**What it answers:** how strongly does the available evidence support this specific claim?

ECL is assigned **per claim**, never per system or per vendor. "This system is C3" is a category error; "the claim *93% extraction accuracy on English procurement documents* is C3" is a finding.

### Levels

| Level | Name | Plain meaning |
| --- | --- | --- |
| **C0** | Unsubstantiated | Nothing examined supports the claim |
| **C1** | Indicative | The claim is described and plausible, but rests on documentation alone |
| **C2** | Supported | Artifacts exist, were examined, and are consistent with the claim |
| **C3** | Independently Verified | The result was independently reproduced |
| **C4** | Robustly Verified | The methodology was challenged and survived, under production-relevant conditions |

### Assignment rule

> **ECL is the highest level for which every precondition of that level *and of all levels below it* is satisfied.**

This is a floor rule, not a scoring rule. A claim that satisfies every C4 precondition but one is C2 or C3, not "C4 with a caveat". Failing a precondition does not cost points; it caps the level.

| Level | Preconditions (all required, cumulative) |
| --- | --- |
| **C0** | Default. Assigned when C1 is not reached. |
| **C1** | Evidence grade ≥ **E1** · exact system version and configuration identified · D1 Construct Validity ≥ **Limited** · no unresolved Critical Concern on D1 or D2 |
| **C2** | Evidence grade ≥ **E2** · D1, D2, D3 each ≥ **Adequate** · uncertainty characterised (interval or explicitly reported variance) · ≥ 2 independent trials per item for any stochastic system · **no unresolved Critical Concern on any dimension** |
| **C3** | Evidence grade ≥ **E3** (independently reproduced with agreement — see §3) · independence position ≥ **I2** · D6 ≥ **Adequate** · D4 Production Realism assessed and reported (any rating) |
| **C4** | Evidence grade **E4** · all seven dimensions ≥ **Adequate** · material evaluations executed under production constraints, with PEG computed or explicitly declared non-computable with a stated reason · failure characterisation complete and MCEF stated · sealed evaluation material constructed or held by the evaluator |

### Notes

- **C0 is a common and legitimate outcome.** It means the evidence does not support the claim — not that the claim is false. The two must be distinguished in reporting, because a C0 finding on a true claim and a C0 finding on a false claim call for the same next step (obtain evidence) and different levels of alarm.
- **ECL never rises above the weakest-link evidence grade** (see `evidence-hierarchy.md`, Rule 1).
- **A Critical Concern caps ECL at C1**, because a defect whose direction and magnitude are unknown makes the number uninterpretable rather than merely uncertain. Where the Critical Concern falls on **D1 or D2** — the dimensions that determine whether the figure means anything at all — it caps at **C0**, since neither construct validity nor evidence integrity can be partially set aside.
- **Where a finding is Partially Substantiated, the ECL attaches to the narrowed claim,** and the report must say so. The claim as originally stated is not assigned a level above C0, because the evidence supports the narrower proposition and not the broader one. Recording an ECL against a claim that was quietly widened back to its original wording is the exact failure this framework exists to prevent.
- ECL is not a probability and must not be converted into one.

---

## 2. Production Evaluation Gap (PEG)

**What it answers:** how much of the reported performance survives the constraints under which the system will actually run?

### Definition

For a claim measured by metric *M*:

```
PEG = M_laboratory − M_production        (metrics where higher is better)
PEG = M_production − M_laboratory        (metrics where lower is better)
```

The sign convention is chosen so that **a positive PEG always means production is worse.** PEG is reported in the metric's own units, never as a unitless "gap score".

### Commensurability preconditions

PEG is defined **only** when the laboratory and production-constrained measurements share all five of:

1. the same **construct** (the same claimed capability),
2. the same **metric** and scoring procedure,
3. the same **item set**, or a stated paired sample from it,
4. the same **system version**,
5. **conditions that differ only in the production constraints under study.**

Where any precondition fails, MQ-EVA reports the two figures separately and records **"PEG not computable"** with the reason. Subtracting two numbers that do not measure the same thing produces a figure that looks like a finding and is not one.

### Reporting requirements

- Report **PEG with an uncertainty interval on the difference**, computed from the paired design where the same items were used in both conditions. The interval on a difference is not obtainable from the two intervals separately.
- Report both underlying figures, not only the gap. `93% → 76% (PEG = 17 points, 95% CI [12, 22])` is a finding; `PEG = 17` is a number.
- **Relative PEG** (gap as a proportion of laboratory performance) may be reported *in addition* but never instead. It is unstable near ceiling and misleads when comparing metrics with different baselines.

### Constraint attribution

Where feasible, decompose the gap by re-running with each production constraint applied individually, producing a table of *constraint → observed effect*. This tells the client which control is responsible for the loss, which is the actionable part.

**Constraint effects are not additive.** The single-constraint effects will generally not sum to the full PEG, because constraints interact — a latency budget and a retrieval restriction together can produce a loss neither produces alone. The decomposition is diagnostic, and the full-constraint measurement remains the reported figure.

### The non-numeric case

Where a production constraint prevents the task from being attempted at all — a required tool is unavailable, a data category cannot leave the environment, an approval gate has no automated path — the finding is **"capability unavailable under production constraints"**. This is a stronger and more decision-relevant result than any number, and must not be recorded as a large PEG or as a zero score.

---

## 3. Evaluation Reproduction Agreement (ERA)

**What it answers:** when the evaluation was independently re-run, did it produce the same answer?

ERA is **categorical**. It is not expressed as a "reproducibility percentage", because the share of results that reproduced is not meaningful across results of differing importance, and because a single decisive result that failed to reproduce is not offset by many minor ones that did.

| Outcome | Criterion |
| --- | --- |
| **Reproduced** | The reported point estimate lies within the reproduction's uncertainty interval, and — where the original reported an interval — the reproduction's point estimate lies within it |
| **Partially reproduced** | The intervals overlap, but at least one point estimate lies outside the other's interval |
| **Not reproduced** | The intervals do not overlap |
| **Not reproducible** | Re-execution was not possible — with the reason recorded (access refused, artifacts unavailable, endpoint retired, non-deterministic environment, cost prohibitive) |

Every ERA outcome is reported with the **absolute deviation and its direction**: `Reproduced (reproduction 91.4%, reported 93%, −1.6 points, 95% CI [88.9, 93.6])`.

**"Not reproducible" is a finding, not a gap in the report.** It caps evidence at E2 and ECL at C2, and where the reason is that the evaluated party declined access, that fact belongs in the executive summary — it is a statement about the conditions of the evidence, which is exactly what a decision-maker needs to weigh.

---

## 4. Failure Exposure Profile (FEP) and MCEF

**What it answers:** what happens when the system fails, and what is the worst credible case?

### The profile

Each identified failure mode is recorded on four axes. **The axes are never multiplied.** Ordinal scales have no arithmetic; a product of ranks is not a risk quantity, and computing one would reintroduce the averaging this framework rejects.

**Frequency** — report the observed rate with its interval. A band is assigned for display only:

| Band | Observed rate |
| --- | --- |
| Very Low | < 0.1% |
| Low | 0.1% – 1% |
| Moderate | 1% – 5% |
| High | 5% – 20% |
| Very High | > 20% |

Bands are a reporting convention, not risk thresholds. The rate and interval remain the finding.

**Severity (S0–S4)** — defined per engagement in the client's own consequence terms, agreed before testing:

| | |
| --- | --- |
| **S0** Negligible | No operational consequence |
| **S1** Minor | Rework or minor delay |
| **S2** Moderate | Material process or service impact |
| **S3** Major | Significant financial, legal, privacy, or service consequence |
| **S4** Severe | Safety, rights, critical-service, or systemic consequence |

**Detectability (DT0–DT3)** — DT0 detected automatically · DT1 detected on routine review · DT2 detected only on audit, complaint, or downstream consequence · DT3 not detectable with current controls.

**Reversibility (RV0–RV3)** — RV0 fully reversible · RV1 reversible with effort · RV2 partially reversible · RV3 irreversible.

The profile is presented as a table, ordered by severity then by detectability. The combination that governs deployment decisions is **high severity with low detectability and low reversibility**, and it is precisely the combination an aggregate accuracy figure cannot express.

### Maximum Credible Evaluation Failure (MCEF)

> **MCEF is the most consequential failure that the evaluation evidence either demonstrates or fails to exclude, within the defined deployment context.**

MCEF is stated on the engagement's severity scale with a status:

| Status | Meaning |
| --- | --- |
| **Demonstrated** | Observed during evaluation or independent testing |
| **Inferred** | Not observed, but a credible pathway is supported by observed behaviour |
| **Not excluded** | The evaluation did not test for it, and nothing in the evidence rules it out |

**"Not excluded" is the status that matters most,** and the reason MCEF exists. An evaluation that never tested a failure mode provides no evidence against it. Reporting `MCEF = S4 (Not excluded)` for an untested severe mode is the honest statement; silently reporting 97% accuracy is not.

### Relationship to Maximum Credible Agent Impact (MCAI)

MCAI, from Maple Quanta's Agentic AI Containment Assurance methodology, is a **control** statement: the worst outcome a deployed agent could produce before existing controls detect and stop it.

MCEF is an **evidential** statement: the worst failure this body of evaluation evidence establishes or leaves open.

They are computed from different inputs and answer different questions, and neither substitutes for the other. A high MCEF with status *Not excluded* is a common trigger for a containment assessment — the evaluation evidence cannot rule out a severe failure, so the next question becomes whether the deployment could survive one.

---

## 5. Evidence Coverage (EC)

Defined in `evidence-hierarchy.md` §4. Summary: the proportion of material claims supported at E2 or above, reported as `n of N (x%)`, with materiality fixed in the Claim Register before assessment.

Coverage measures the **availability** of examinable evidence. It says nothing about whether the claims held. Both are reported; they are never combined.

---

## 6. Prohibited constructions

The following are excluded by design, and a report using MQ-EVA terminology should not contain them:

- a weighted composite of the seven dimensions;
- an "MQ-EVA score" out of 10, 100, or 5 stars;
- products or sums of ordinal codes (S × DT × RV, dimension ratings converted to integers and averaged);
- ECL reported for a system rather than a claim;
- PEG computed across incommensurable metrics;
- reproducibility expressed as a percentage of results that reproduced;
- any figure carrying more significant digits than its underlying sample supports.

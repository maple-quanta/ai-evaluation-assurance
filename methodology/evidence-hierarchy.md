# Evidence Hierarchy

**MQ-EVA 1.0.0**

Every MQ-EVA finding carries an evidence grade. The grade states *what kind of thing* supports the finding, independently of how confident the person presenting it sounds.

---

## 1. The ladder

| Grade | Name | What it means | What it does not mean |
| --- | --- | --- | --- |
| **E0** | **Assertion** | A party states the result or property. No supporting artifact was offered or found. | That the statement is false. E0 is a statement about evidence, not about truth. |
| **E1** | **Documentation** | A written description exists: methodology, system card, evaluation report, architecture note, declared results. | That the described procedure was followed, or that the reported number came from it. |
| **E2** | **Artifact** | The underlying evaluation artifacts exist and were inspected: per-trial traces, datasets, prompts and system instructions, configurations, scoring code, raw outputs. | That the artifacts are complete, or that re-running them reproduces the figure. |
| **E3** | **Reproduced** | Maple Quanta re-executed the evaluation under controlled conditions and obtained a result consistent with the reported one. | That the evaluation *design* is sound. A contaminated benchmark reproduces perfectly. |
| **E4** | **Adversarially Validated** | The methodology itself was challenged — for contamination, shortcuts, gaming, hidden assistance, grader manipulability, and selective reporting — and the result survived. | That the system will not fail in deployment. E4 is the ceiling for evaluation evidence, not for system assurance. |

### The two rules that make the ladder useful

**Rule 1 — The grade is the weakest link.** A finding's grade is the *lowest* grade among the elements the finding depends on. A reproduction (E3) that relied on a dataset whose provenance is only asserted (E0) is an E0 finding. Assurance does not average.

**Rule 2 — The ladder is not automatically climbable.** E3 is unavailable where reproduction is not permitted or not feasible; E4 is unavailable where the evaluator cannot construct or obtain uncontaminated material. When a rung is unreachable, MQ-EVA records **why** — "E3 not attained: vendor declined re-execution access" is itself a finding about the evidence, and often a more consequential one than the rating it caps.

---

## 2. Why these rungs

The rungs are chosen so that each represents a *different failure being excluded*, not a different degree of enthusiasm.

- **E0 → E1** excludes the possibility that no method exists at all.
- **E1 → E2** excludes the possibility that the described method was not the executed method. This is the rung at which undisclosed exclusions, missing runs, and mismatched model versions become visible, because these are invisible in a report and visible in traces.
- **E2 → E3** excludes the possibility that the artifacts do not produce the reported figure — arithmetic errors, selective aggregation, transcription, and endpoint drift.
- **E3 → E4** excludes the possibility that a perfectly reproducible evaluation measures the wrong thing. **This is the rung most often missing**, and it is the reason MQ-EVA exists: a contaminated benchmark, a manipulable grader, and an over-elicited configuration all reproduce faithfully.

E3 answers *"is the number real?"* E4 answers *"does the number mean what it is being used to mean?"* A great deal of evaluation practice stops at the first question, and most consequential errors live in the second.

---

## 3. Relationship to the Containment Assurance evidence ladder

Maple Quanta's Agentic AI Containment Assurance methodology uses its own E0–E4 ladder: Assertion, Documentation, Inspection, Test, Operational.

**The two ladders share a naming convention and a philosophy. They are not interchangeable, and grades must not be transferred between them.** They terminate in different places because they answer different questions:

| | Containment Assurance | MQ-EVA |
| --- | --- | --- |
| Question | Does this control work? | Does this evidence support this claim? |
| Top rung | **E4 Operational** — the control is observed working in real conditions | **E4 Adversarially Validated** — the methodology survived challenge |
| Direction of proof | Demonstrating a control holds | Attempting to break the reasoning behind a number |

A containment E4 concerns a control operating in production. An MQ-EVA E4 concerns a methodology surviving attack. A report citing both must label which ladder each grade belongs to.

---

## 4. Evidence Coverage

**Evidence Coverage (EC)** is the proportion of *material* claims supported at **E2 or above**.

```
EC = (material claims supported at E2 or above) / (total material claims)
```

Reported as **"n of N material claims"** with the ratio, never as a bare percentage. `12 of 18 (67%)` is informative; `67%` invites the reader to imagine a precision that does not exist.

Definitions that keep this from being a marketing number:

- **Material claim** — a claim that, if false, would change the decision the evidence is being used to support. Materiality is agreed with the client and recorded in the Claim Register *before* assessment, so the denominator cannot be adjusted after the fact.
- **Supported at E2** — artifacts exist for the claim and were inspected. Inspection may find the claim *unsupported*; coverage measures the availability of evidence, not the favourability of findings.
- The E2 threshold — Coverage counts whether there is something real to examine. A portfolio of confident E1 documentation with no artifacts behind it is precisely the condition this metric is designed to expose.

**Coverage is not quality.** An engagement can reach 100% coverage and conclude that every claim is unsupported. The two are reported side by side and must never be collapsed.

---

## 5. Recording evidence

Every evidence item in the Evidence Register carries: an identifier; type; description; controlled location (a reference, never the material itself where sensitive); optional cryptographic digest; collection timestamp and collector; the claims it supports; and its grade with justification.

Two handling rules:

1. **Never record secrets.** Credentials, keys, tokens, and personal data are referenced by controlled location, never embedded. Where evaluation traces contain sensitive content, the register records the reference and the redaction state.
2. **Preserve what a re-reader would need.** The test of a sufficient register is whether a competent evaluator, given it a year later, could tell what was measured and re-run it. Model version, configuration, prompts, and scoring code are load-bearing for that test; a summary table is not.

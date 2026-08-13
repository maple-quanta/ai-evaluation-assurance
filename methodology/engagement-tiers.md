# Engagement Tiers

**MQ-EVA 1.0.0**

Three tiers. The distinction is not depth for its own sake — it is **what Maple Quanta executes itself**, which is what determines the evidence grade the engagement can reach.

| | **Tier 1 — Evaluation Evidence Review** | **Tier 2 — Independent Evaluation** | **Tier 3 — High-Assurance Evaluation** |
| --- | --- | --- | --- |
| MQ executes tests | No | Yes | Yes, including environment assurance |
| Highest attainable evidence grade | **E2** | **E3** | **E4** |
| Highest attainable ECL | **C2 Supported** | **C3 Independently Verified** | **C4 Robustly Verified** |
| Phases | 1–3, 7–8 | 1–5, 7–8 | 1–8 |
| Typical duration | 2–3 weeks | 5–8 weeks | 8–14 weeks |

Durations are indicative and scale with the number of material claims and the access granted.

---

## Tier 1 — Evaluation Evidence Review

**For organisations that already hold evaluation reports and need an independent read before acting on them.**

Includes: claims inventory and materiality determination; evaluation reconstruction from supplied artifacts; methodology and construct-validity review; contamination and gaming analysis; statistical review; scoring trust-boundary review; independence assessment; Evidence Coverage; scorecard; per-claim findings and ECL; Evaluation Disclosure Sheet with gaps identified; remediation roadmap.

Excludes: any re-execution.

**The ceiling is structural, not a limitation of effort.** Without re-execution the engagement cannot reach E3, so no claim can exceed C2. Tier 1 is the right instrument when the question is *"is this evidence good enough to rely on?"* and the honest answer is often *"no, and here is specifically why"* — which does not require re-running anything.

Tier 1 is frequently the highest-value tier per dollar, because the most consequential defects — undisclosed exclusions, mismatched model versions, contaminated benchmarks, manipulable graders, an English test set behind a bilingual claim — are found by reading artifacts, not by testing.

---

## Tier 2 — Independent Evaluation

**For organisations that need the result verified rather than reviewed.**

Adds to Tier 1: independent reproduction of key results, with repeated trials, seed variation, and benign prompt perturbation; **sealed evaluation material constructed by Maple Quanta and not disclosed to the vendor**; alternate and held-out datasets; production-constrained re-execution of material evaluations; PEG with paired uncertainty intervals and constraint attribution; ERA outcomes with deviations.

The sealed set is the load-bearing component. It is the only reliable defence against contamination for a claim that matters, and it is the reason Tier 2 answers a question Tier 1 cannot: not *"is the reported number defensible?"* but *"does the capability exist when the system has not seen the test?"*

Requires: access sufficient to execute against the system in a controlled configuration, and a written testing authorisation.

---

## Tier 3 — High-Assurance Evaluation

**For agentic systems, government systems, regulated use cases, and safety-critical or high-impact deployments.**

Adds to Tier 2: evaluation environment integrity assurance, including sequestration verification, isolation testing, and **scoring trust-boundary testing** — establishing whether the evaluated system could influence its own score; failure stress testing across the full condition set with FEP and MCEF; production simulation under the complete constraint set including approval gates and degraded services; evaluation governance review covering who set scope, who could veto, and what was excluded; strengthened evidence preservation with hashing, timestamping, and chain of custody; and adversarial validation of the methodology itself, which is what E4 means.

Tier 3 is the only tier that can reach **C4 Robustly Verified**, and it reaches it for specific claims, not for the system.

**Referral rule.** Where Tier 3 identifies deployment-side containment questions — what the agent could reach or do in production — those are referred to Agentic AI Containment Assurance rather than absorbed. The scope boundary is enforced in both directions.

---

## Procurement-cycle placement

MQ-EVA is designed to be applied at four points, and its value is highest at the first.

### Pre-procurement — designing what evidence will be required

Before an RFP is issued, Maple Quanta helps design: acceptance criteria expressed as testable claims rather than adjectives; the evaluation methodology bidders must follow; minimum evidence and disclosure requirements, based on the Evaluation Disclosure Sheet; a **private evaluation set** held by the buyer and never released; and the conditions under which vendor-supplied evidence will and will not be accepted.

This is the highest-leverage intervention available, because it makes the evidence comparable **before** three vendors have each optimised a different benchmark. Once bids arrive with incommensurable evidence, no amount of downstream analysis fully recovers the comparison.

### During procurement — validating vendor claims

Independent assessment of each bidder's evidence against the same standard, producing per-claim findings and ECLs that can be compared across bids. The output answers the question a procurement officer actually has: *are these three claims comparable, and which of them are supported?*

### Before production acceptance — final production-constrained evaluation

Re-evaluation of material claims under the organisation's real security policies, network restrictions, identity boundaries, bilingual requirements, latency limits, privacy controls, document formats, user workflows, and approval gates. PEG is computed here, and it is the figure most likely to change an acceptance decision.

### Post-deployment — periodic reassessment

Reassessment on the triggers in `workflow.md`: model or endpoint change, configuration change, corpus change, control change, scope expansion, or an MQ-AICIR incident bearing on an assessed claim.

---

## Who this is for

Government of Canada departments and agencies; provincial and municipal governments; regulated industries; financial institutions; healthcare organisations; critical infrastructure operators; organisations procuring foundation models or deploying AI agents; technology vendors seeking independent assessment of their own evaluation evidence; and boards and executives who must accept residual risk before a production deployment.

A vendor commissioning MQ-EVA on its own system is a legitimate engagement and is graded **I2** — third-party, not independently replicated — with the commissioning relationship disclosed in the report. That disclosure is the point: an assessment that hides who paid for it is worth less than one that states it plainly.

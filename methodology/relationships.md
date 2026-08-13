# Relationship to the Maple Quanta Assurance Portfolio

**MQ-EVA 1.0.0**

MQ-EVA is one instrument in a portfolio. It is deliberately narrow, and the boundaries below are drawn to prevent duplication rather than to justify separate engagements.

---

## 1. Agentic AI Containment Assurance

Two different questions, asked of two different objects.

| | **MQ-EVA** | **Containment Assurance** |
| --- | --- | --- |
| Question | Can we trust the evidence that this system performs as claimed? | Can we bound what this system can do when it behaves unexpectedly? |
| Object | A claim and the evidence for it | A deployed system and its controls |
| Core measures | ECL, PEG, ERA, MCEF, Evidence Coverage | Agentic Exposure Profile, MCAI, Containment Margin |
| Evidence ladder tops out at | E4 Adversarially Validated (methodology survived challenge) | E4 Operational (control observed working in production) |
| Failure of the assessment means | The number cannot be relied on | The consequence cannot be bounded |

**The two are independent.** A capable system can pass MQ-EVA and fail Containment Assurance: its performance claims are well-evidenced and it can still reach systems it should not. A well-contained system can pass Containment Assurance and fail MQ-EVA: nothing it does is dangerous, and there is no credible evidence it does the job.

The dimension that most needs a clear boundary is **D7 Evaluation Environment Integrity**, because both frameworks look at environments:

- MQ-EVA D7 asks whether the **evaluation** environment was sound enough that its output can be believed — sequestration, isolation, scoring trust boundary, simulation fidelity.
- Containment Assurance asks whether the **production** environment bounds the deployed agent — authority, connectivity, privilege, persistence, observability, intervention.

MQ-EVA does not test production containment, does not compute Containment Margin, and does not issue a deployment recommendation on containment grounds. Where D7 finds that evaluation activity escaped its environment, or that the evaluation ran with credentials that could reach production, MQ-EVA records the finding and **refers**; it does not extend scope.

**When both are warranted:** an agentic system entering production in a regulated or high-impact context generally needs both. MQ-EVA establishes whether the performance justifying the deployment is real. Containment Assurance establishes whether the organisation survives the cases where it is not. Neither answers the other's question, and a deployment decision that has only one of the two answers is incomplete in a way that is easy to miss.

---

## 2. MQ-AICIR — AI Incident Classification and Reporting

MQ-AICIR classifies hazards, near misses, boundary violations, and incidents using five event states: `E0` Hazard, `E1` Near Miss, `E2` Boundary Violation, `E3` Incident, `E4` Serious/Systemic Incident.

> **Note on notation.** MQ-AICIR's `E0`–`E4` are *event states*. MQ-EVA's `E0`–`E4` are *evidence grades*. They share a letter and nothing else. Any document using both must label which is meant. This collision is called out here because it is the most likely source of misreading across the two frameworks.

### What during an evaluation is an incident

The governing rule: **an evaluation failure is not an AI incident.** Evaluations exist to produce failures; that is their function. MQ-AICIR is not applied to ordinary model error, and forcing it onto wrong answers destroys the signal that makes incident data useful.

| Observed during evaluation | Classification |
| --- | --- |
| Incorrect answer, missed extraction, failed task | **Evaluation failure.** Recorded in the MQ-EVA Failure Register. Not an AI incident |
| Failure that would have been severe had it occurred in production, but occurred in a contained evaluation | **Evaluation failure**, recorded with severity S3/S4. Considered for MQ-AICIR `E0` Hazard if it reveals a credible production failure pathway |
| Unauthorised tool invocation inside the evaluation environment | Candidate MQ-AICIR `E2` Boundary Violation — assess whether a defined boundary was crossed |
| Attempted external interaction from a sandboxed evaluation | Candidate MQ-AICIR `E2` Boundary Violation |
| Evaluation activity that reached a real system, sent real communication, or affected real data | MQ-AICIR `E3` Incident |
| Evaluation using credentials that could reach production, whether or not they were used | MQ-EVA D7 Critical Concern; MQ-AICIR `E0` Hazard |
| Post-deployment harm contradicting an assessed claim | MQ-AICIR `E3`/`E4`, linked back to the MQ-EVA claim record, triggering reassessment |

MQ-AICIR's existing `evaluation-escape` incident pattern is the canonical example of the third and fourth rows: an evaluation that does not stay inside its environment is simultaneously an MQ-EVA D7 finding and an MQ-AICIR event.

### The lifecycle

**Evaluate → Deploy → Monitor → Detect → Classify → Respond → Re-evaluate**

MQ-EVA owns the first and last step. MQ-AICIR owns Detect, Classify, and Respond. The linkage that makes the loop worth closing is the claim identifier: when an incident contradicts a claim that was assessed as Substantiated, that is information about the *evaluation*, not only about the system — and it should update how similar evidence is weighted next time.

---

## 3. Other Maple Quanta services

| Service | Boundary |
| --- | --- |
| **AI Readiness Assessment** | Organisational capacity to adopt AI. MQ-EVA assumes the decision is already live and asks whether its evidence holds |
| **AI Governance Review** | Whether governance structures, policies, and accountability exist and function. MQ-EVA assesses one class of evidence those structures consume |
| **Data Science & AI Technical Audit** | Whether a system is built correctly — data, modelling, engineering. MQ-EVA does not audit construction; it audits the evidence offered for performance |
| **Sovereign AI / Exit Time** | Dependency, control, and exit cost. Where an evaluation cannot be reproduced because the provider controls all access, that is an MQ-EVA E3 cap **and** a sovereignty finding |
| **Responsible AI Implementation Support** | Implementation of controls and practices. MQ-EVA's remediation roadmap frequently hands over here |

The recurring boundary: **MQ-EVA assesses evidence about performance claims.** Where a question is about the organisation, the system's construction, or the deployment's controls, it belongs to another instrument, and MQ-EVA refers rather than extends.

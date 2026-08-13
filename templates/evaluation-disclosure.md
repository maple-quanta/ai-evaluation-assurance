# Evaluation Disclosure Sheet

**Maple Quanta public template · MQ-EVA 1.0.0 · Free to use and adapt with attribution**

Complete one sheet per evaluation. Attach it to any report, bid response, system card, or procurement submission that presents an evaluation result.

**Leave nothing blank.** Where something is unknown, write *"unknown"*. Where something is withheld, write *"withheld — [reason]"*. A blank is ambiguous between "not applicable", "not recorded", and "not disclosed", and those are three very different statements.

This template implements the disclosure elements recommended by the Canadian AI Safety Institute in *What information should AI evaluators share?* (8 July 2026), which advises that **the default posture should be to maximize transparency**, together with the conditions MQ-EVA requires to assess Production Realism and Evaluation Environment Integrity.

**Layered disclosure is expected.** Some material should not be public — safety-critical datasets, adversarial findings that would provide uplift, and test sets that release would contaminate. Mark each withheld item with its disclosure tier: `Public` / `Trusted institutions` / `Developer only`, and state the reason. Withholding with a stated reason is disclosure. Silence is not.

---

## 1. System

| Field | Entry |
| --- | --- |
| Model or system name | |
| **Exact version, snapshot, or endpoint identifier** | |
| Provider | |
| Deployment type (hosted API / self-hosted / on-premises / air-gapped) | |
| Model release or snapshot date | |
| Sampling parameters (temperature, top-p, seed) | |
| Context window and output limits | |
| Scaffolding / orchestration and its version | |
| System instructions (reference or hash) | |

> A product name is not a version. If the endpoint can be updated without notice, say so — it means results are not comparable across time.

## 2. Evaluation

| Field | Entry |
| --- | --- |
| Evaluation date(s) | |
| Evaluator (organisation and team) | |
| **Intent** — what the evaluation is for | |
| **Context of use** it is meant to inform | |
| Evaluation type (benchmark / pilot / red-team / study) | |
| Construct being measured, defined | |
| Dataset name | |
| Dataset provenance and creation date | |
| Publicly available? Sealed? | |
| Languages and regional coverage | |
| Sample size | |
| Item selection method (random / stratified / convenience) | |
| Prompt methodology | |
| **Elicitation effort** — prompt tuning, per-task optimisation, best-of-*n* | |
| Scoring method, and scoring code reference | |
| If model-judged: judge identity, and validation against human agreement | |
| Number of trials per item | |
| Baseline or comparator, and how it was configured | |

## 3. Environment

| Field | Entry |
| --- | --- |
| Tools available | |
| Tools real or stubbed | |
| Network access during evaluation | |
| Network restrictions applied | |
| Permissions and identity boundaries | |
| Credentials present in the environment | |
| **Could those credentials reach production?** | |
| Rate limits applied | |
| Latency budget | |
| Cost ceiling | |
| Human approval gates | |
| Hardware / infrastructure | |
| **Could the evaluated system influence its own score?** | |
| Was logging held outside the evaluated system's control? | |
| Human intervention during evaluation, and its effect on the reported figure | |

> The two bold questions are the ones most often unanswered and most often decisive. If a `no` cannot be evidenced, the honest entry is *"not established"*.

## 4. Results

| Field | Entry |
| --- | --- |
| Metric name and definition | |
| Central estimate | |
| **Uncertainty interval and its confidence level** | |
| Variance across trials | |
| Sensitivity to prompt rewording and seed change | |
| **Population the figure holds for** | |
| Failure distribution — not only the aggregate | |
| Error asymmetry (false positives vs false negatives) | |
| Calibration, where the system expresses confidence | |
| Runs planned / executed / reported | |
| **Cases or runs excluded, the criterion, and whether it was set before results were seen** | |
| Number of configurations, prompts, or checkpoints tried before this one | |

## 5. Limitations

| Field | Entry |
| --- | --- |
| Known or suspected contamination | |
| Unresolved uncertainty | |
| Scope limitations — what this does *not* measure | |
| Where the result should **not** be expected to generalise | |
| **Conflicts of interest** — financial, contractual, or otherwise | |
| Who set the scope, and could the evaluator add tests? | |
| Who holds approval over publication? | |
| Extrapolations the evidence does not support | |
| Conditions that would invalidate this result | |

---

## Declaration

> The evaluation described above was conducted as stated. All executed runs are accounted for. Exclusions, elicitation effort, human involvement, and conflicts of interest are disclosed. Items marked *withheld* are withheld for the stated reason and are available to [tier].

**Completed by:** ______________________  **Role:** ______________________  **Date:** ____________

---

*Template published by Maple Quanta Inc. under MQ-EVA 1.0.0. Free to use, adapt, and redistribute with attribution. Completing this sheet is a disclosure exercise, not a Maple Quanta assessment, and does not constitute assurance, certification, or endorsement of the results it records.*

# Research Assessment

**Status:** Background research supporting MQ-EVA 1.0.0
**Compiled:** August 2026
**Purpose:** Establish what authoritative guidance already exists on AI evaluation quality, what it does and does not settle, and where an independent assurance methodology adds something that is not already provided.

Every source below is classified by evidentiary weight. This classification is applied throughout MQ-EVA and is not a courtesy: a published international standard, a draft standard, a government guidance blog post, a peer-reviewed study, and a vendor system card are five different kinds of thing, and treating them interchangeably is one of the failure modes this framework exists to correct.

| Class | Meaning |
| --- | --- |
| **PS** | Published standard — approved and issued by a recognised standards body |
| **DS** | Draft standard — under development; content may change before publication |
| **GG** | Government guidance — issued by a national body; authoritative but not binding as a standard |
| **AR** | Academic research — peer-reviewed or preprint; weight depends on method, not venue |
| **VE** | Vendor evaluation — produced by, funded by, or dependent on the party whose system is evaluated |
| **MQ** | Maple Quanta recommendation — our own position, distinguished from all of the above |

---

## 1. NIST

### 1.1 AI Risk Management Framework (PS-equivalent; voluntary framework)

**NIST AI 100-1, AI Risk Management Framework 1.0**, released 26 January 2023, remains the current finalised version as of August 2026. It organises AI risk management into four functions — GOVERN, MAP, MEASURE, MANAGE — and is voluntary rather than binding.

- Primary source: <https://www.nist.gov/itl/ai-risk-management-framework>

**Relevance to evaluation assurance.** The MEASURE function is where evaluation lives, and AI RMF is explicit that measurement must be tied to context of use. What AI RMF deliberately does *not* provide is a method for judging whether a specific evaluation someone else has already run was competently designed and honestly reported. It tells an organisation to measure; it does not tell a procurement officer whether the measurement in front of them is trustworthy.

### 1.2 Generative AI Profile (PS-equivalent; companion profile)

**NIST AI 600-1, Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile**, released 26 July 2024. Maps the four AI RMF functions to risk categories specific to generative AI, including confabulation, data provenance, and information integrity.

- Primary source: <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

**Relevance.** Establishes that generative systems carry risk categories that classical accuracy measurement does not capture. This supports the MQ-EVA position that an aggregate benchmark score is an inadequate evidentiary basis for a deployment decision involving a generative system.

### 1.3 TEVV and TEVV-Athlon (DS — initial public draft)

**NIST AI 200-2, The TEVV-Athlon Framework for Evaluating AI Systems**, released as an **initial public draft on 7 August 2026**, open for public comment through 6 October 2026. It is a four-stage method for developing customised assessments of AI systems based on organisational TEVV objectives, in which "AI systems are tested via a set of Events and Tools which produce data on Blocks related to measurement concepts of interest." It is explicitly designed to be extensible across statistical ML models, large language models, multi-modal systems, and agentic systems.

- Primary sources: <https://www.nist.gov/artificial-intelligence/ai-research/tevv-athlon-framework-evaluating-ai-systems> and <https://doi.org/10.6028/NIST.AI.200-2.ipd>

**MQ note.** This is a **draft**. It must not be cited as a settled requirement, and MQ-EVA does not claim conformance to it. Its structural contribution — separating the measurement concept from the event that produces data about it — is directly compatible with the MQ-EVA distinction between a *claim* and the *evidence offered for that claim*, and MQ-EVA is positioned to be revised toward it as it matures.

### 1.4 ARIA (GG — programme)

**Assessing Risks and Impacts of AI (ARIA)**, announced 26 July 2024, addresses sociotechnical evaluation — whether an AI technology is valid, reliable, safe, secure, private and fair once deployed, as opposed to in a laboratory. In February 2026 ARIA's sociotechnical assessment methods were reported as being folded into the broader TEVV programme.

- Primary source: <https://www.nist.gov/news-events/news/2024/05/nist-launches-aria-new-program-advance-sociotechnical-testing-and>

**Relevance.** ARIA's central premise — that laboratory measurement and deployed behaviour diverge — is the same premise underlying the MQ-EVA **Production Evaluation Gap**. ARIA is a research programme, not a procurement instrument; it does not produce an assurance opinion about a specific organisation's specific deployment.

### 1.5 AITE (GG — programme)

**NIST Artificial Intelligence Technology Evaluation (AITE)**, announced 27 July 2026 and run by NIST's Technology Test and Evaluation Division. AITE provides a **sequestered environment** that, in NIST's words, "mitigates the risk of train/test data contamination to ensure rigorous, objective assessment." Data providers submit original datasets with meaningful tasks; model providers submit models and receive comparative performance insight without gaining the evaluation data for training. Initial evaluations, beginning August 2026, cover image analysis with large vision language models across quantum science, genomics, and public safety.

- Primary source: <https://www.nist.gov/news-events/news/2026/07/announcing-nists-artificial-intelligence-technology-evaluation-aite>

**Relevance.** AITE is the strongest institutional endorsement to date of two MQ-EVA principles: that **contamination is a first-order threat to evaluation validity**, and that **sequestration of test data is a structural control rather than a matter of good intentions**. It is also directly relevant to MQ-EVA's *Evaluation Environment Integrity* dimension. AITE covers a small set of domains and does not evaluate an organisation's own deployment under its own constraints.

---

## 2. Canada

### 2.1 Canadian AI Safety Institute (GG)

CAISI is led by Innovation, Science and Economic Development Canada, drawing on the National Research Council and CIFAR, with research partners including Mila, the Vector Institute, and Amii. Canada is a founding member of the international network of AI safety institutes announced at the AI Seoul Summit in May 2024.

- Primary source: <https://ised-isde.canada.ca/site/ised/en/canadian-artificial-intelligence-safety-institute>

### 2.2 "What information should AI evaluators share?" (GG — 8 July 2026)

This is the single most directly relevant piece of Canadian guidance for this service, and MQ-EVA's disclosure requirements are built to satisfy it. CAISI argues that **"the default posture should be to maximize transparency"** and sets out what evaluators should communicate:

1. the **intent** of the evaluation and the **context(s) of use** it is meant to inform;
2. the **methodology**, including metrics, datasets, and evaluation protocols;
3. the **model or system configurations** tested;
4. **uncertainty, limitations, and potential sources of error**;
5. any **potential conflicts of interest**.

It further asks for measurement constructs and protocols to be specified, datasets to be described including creation date, language, and regional sensitivity, confidence intervals to be reported, and error-mitigation and human-auditing extent to be stated. It recognises legitimate limits on disclosure — safety-critical datasets, adversarial findings that would give uplift to malicious actors, and test sets that would be contaminated by release — and proposes **layered disclosure**, with different detail for public release, trusted institutions, and developers.

- Primary source: <https://ised-isde.canada.ca/site/ised/en/canadian-artificial-intelligence-safety-institute/what-information-should-ai-evaluators-share>

**Relevance.** The MQ-EVA **Evaluation Disclosure Sheet** is designed as a concrete, fillable instrument implementing this guidance, including its layered-disclosure principle. CAISI describes what should be disclosed; it does not provide a method for assessing a disclosure that is incomplete, nor an opinion on whether the underlying claim survives scrutiny. That assessment step is the gap MQ-EVA fills.

### 2.3 International Network for Advanced AI Measurement, Evaluation and Science (GG)

Reported by the UK AI Security Institute on 23 July 2026, the network — convened in Seoul across institutes from eleven countries — published shared best practice covering evaluation design, comparability, capability elicitation, and tracking and debugging. Contributions include Singapore's work on evaluating complete *systems* rather than isolated models in realistic environments, Canada's work on disclosure, and France's INESIA recommendation to establish **"decision-relevance"** first and use **"lightweight testing"** before deeper analysis where resources are constrained.

- Primary source: <https://www.aisi.gov.uk/blog/international-evaluation-best-practice-and-open-questions-in-ai-measurement>

**Relevance.** Two points are load-bearing for MQ-EVA. First, **capability elicitation** is now recognised internationally as part of evaluation methodology — which means that scaffolding, prompt optimisation, and tool availability are properties of the *result*, not incidental details, and must be disclosed. Second, **decision-relevance first** matches the MQ-EVA rule that assurance effort is proportional to the consequence of the decision the evidence supports.

---

## 3. ISO/IEC

Statements below distinguish published standards from drafts. MQ-EVA does not certify conformity to any of them, and nothing in this framework should be read as an ISO/IEC requirement.

| Standard | Title (abbreviated) | Status |
| --- | --- | --- |
| **ISO/IEC 42001:2023** | AI management system (AIMS) — requirements | **PS** |
| **ISO/IEC 23894:2023** | AI — Guidance on risk management | **PS** |
| **ISO/IEC 42005:2025** | AI system impact assessment | **PS** (published 2025) |
| **ISO/IEC 42006:2025** | Requirements for bodies providing audit and certification of AIMS | **PS** (published 7 July 2025) |
| **ISO/IEC 42007** | High-level framework and guidance for the development of conformity assessment schemes for AI systems | **DS** — Draft International Standard |
| **ISO/IEC 25059:2023** | SQuaRE — Quality model for AI systems | **PS** |
| **ISO/IEC TS 4213:2022** | Assessment of machine learning classification performance | **PS** (Technical Specification; a broader revision covering classification, regression, clustering and recommendation is in progress) |
| **ISO/IEC TR 24029-1:2021** | Robustness of neural networks — Part 1: Overview | **PS** (Technical Report) |
| **ISO/IEC 24029-2:2023** | Robustness of neural networks — Part 2: Methodology for the use of formal methods | **PS** |

- Primary sources: <https://www.iso.org/standard/42005>, <https://www.iso.org/standard/42006>, <https://www.iso.org/standard/89967.html> (42007, draft), <https://www.iso.org/standard/79804.html> (24029-2), <https://www.iso.org/standard/79799.html> (TS 4213)

**Relevance and limits.**

- **42001 and 23894** govern the management system and risk process around AI. They require that risks be identified and controls be operated. They do not adjudicate whether a particular performance claim is supported by the evidence offered for it.
- **42005** structures impact assessment — foreseeable effects on individuals, groups, and society. Complementary to, and distinct from, the question of whether a measured performance figure is real.
- **42006** is the standard governing *certification bodies*. Its existence is the clearest possible reason for MQ-EVA to state plainly that **it is not a certification scheme and Maple Quanta is not an accredited certification body**. Assurance and certification are different instruments, and conflating them is a misrepresentation.
- **42007 is a draft.** It is the emerging framework for how AI conformity assessment schemes should be constructed, developed in ISO/IEC JTC 1/SC 42 with ISO CASCO. MQ-EVA tracks it; MQ-EVA does not claim alignment with an unpublished document.
- **25059** extends the SQuaRE quality model to AI, adding robustness as a sub-characteristic of reliability. It supplies vocabulary for quality characteristics but not a method for auditing a third party's evaluation.
- **TS 4213** is the closest published standard to statistical evaluation practice, specifying methodologies for measuring classification performance. It predates the current generation of agentic and generative evaluation problems and does not address contamination, elicitation, or scaffolding.
- **24029-1/-2** address robustness of neural networks, with Part 2 covering formal methods. Formal verification is applicable to a narrow class of properties and models; it is not a general answer to whether a benchmark score is trustworthy.

**Net position.** The ISO/IEC 42000-series governs *the organisation that builds or uses AI* and *the bodies that certify those organisations*. The 25000-series and 24029 supply quality vocabulary and specific robustness techniques. **None of them provides a method for independently interrogating an evaluation result that has already been produced and is being used to justify a decision.** That is the gap.

---

## 4. Technical research

These are cited as academic research (AR). Each is used for a specific, checkable claim.

### 4.1 Construct validity in benchmarks

**Bean, A. M., et al. (2025). "Measuring what Matters: Construct Validity in Large Language Model Benchmarks."** arXiv:2511.04703. A systematic review that screened tens of thousands of articles from major NLP and ML venues and reviewed 445 benchmark articles in detail, using 29 expert reviewers. It reports widespread patterns that undermine the validity of resulting claims — contested or unclear construct definitions, convenience sampling, and, notably, that **only 6% of the 445 benchmarks reviewed included uncertainty estimates, error bars, or statistical significance tests when comparing results between models**. It closes with eight recommendations for benchmark developers.

- <https://arxiv.org/abs/2511.04703>

**Load-bearing consequence for MQ-EVA.** If most published benchmarks do not report uncertainty, then a client presenting a benchmark comparison ("Model A beat Model B") frequently has no basis for the comparison itself, independent of any question about contamination. This is why *Statistical Reliability* is a separate MQ-EVA dimension rather than a sub-item.

### 4.2 Interdisciplinary review of benchmarking

**Eriksson, M., et al. (2025). "Can We Trust AI Benchmarks? An Interdisciplinary Review of Current Issues in AI Evaluation."** European Commission Joint Research Centre. Published in the *Proceedings of the AAAI/ACM Conference on AI, Ethics, and Society* 8(1), 850–864, DOI 10.1609/aies.v8i1.36595; preprint arXiv:2502.06559. A meta-review of roughly 100 studies of shortcomings in quantitative benchmarking, covering dataset-creation bias, inadequate documentation, data contamination, failure to distinguish signal from noise, and broader sociotechnical problems including misaligned incentives and gaming.

- <https://arxiv.org/abs/2502.06559>

### 4.3 Statistical treatment of evaluations

**Miller, E. (2024). "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations."** arXiv:2411.00640. Treats evaluation questions as drawn from an unseen super-population and gives formulas for analysing evaluation data, comparing two models, and planning an evaluation experiment — including clustered standard errors, paired comparison, variance reduction, and power analysis.

- <https://arxiv.org/abs/2411.00640>

**Why MQ-EVA uses this rather than generic significance testing.** The practical failure in evaluation reporting is rarely the absence of a *p*-value; it is unreported variance, unpaired comparison across models, and treating one run as a measurement. Miller's framing supports the MQ-EVA requirement for interval reporting and paired designs without mandating null-hypothesis significance testing where it is inappropriate.

### 4.4 Independent evaluation access

**Longpre, S., et al. (2024). "A Safe Harbor for AI Evaluation and Red Teaming."** arXiv:2403.04893. Argues that existing researcher-access programmes are inadequate substitutes for independent research access because they have limited community representation, inadequate funding, and lack independence from corporate incentives; proposes legal and technical safe harbours plus structured access.

- <https://arxiv.org/abs/2403.04893>

**Frontier AI auditing (2026).** arXiv:2601.11699 sets out a vision for frontier AI auditing as rigorous third-party verification based on deep, secure access to non-public information, and proposes graduated AI Assurance Levels from time-bounded system audits through continuous, deception-resilient verification.

- <https://arxiv.org/abs/2601.11699>

**Load-bearing consequence.** Independence is a *degree*, determined by access, funding, and control over scope — not a binary earned by hiring an outside firm. MQ-EVA's independence dimension therefore grades the conditions of the evaluation, and MQ-EVA applies that grading to its own engagements.

### 4.5 Evaluation gaming and reward hacking

Documented benchmark-integrity failures in agentic coding evaluation are now numerous enough to be treated as an expected condition rather than an exception. The recurring structural defect is that **the evaluated system is inside the trust boundary of the scoring mechanism**: where an agent can write to the filesystem that the grader later reads, or reach network resources containing reference solutions, a "success" may record successful manipulation of the scorer rather than successful completion of the task. Public remediation of exactly this class of defect in widely used agentic coding benchmarks — stripping future repository history from evaluation images so that agents cannot retrieve the fix, and hardening graders against agent-written files — is a matter of public record in those benchmarks' own issue trackers.

METR's published agent evaluation work is the most useful public reference on both agent measurement methodology and on reward hacking observed during evaluation runs.

- <https://metr.org/time-horizons/>
- <https://metr.org/research/>

**MQ note.** MQ-EVA treats "the scoring mechanism is not manipulable by the evaluated system" as a **critical** property. Its absence is a Critical Concern regardless of any other strength, because every number produced by that evaluation is unreliable in an unknown direction.

### 4.6 Agent capability measurement

METR's task-completion time-horizon methodology fits a logistic curve of success probability against human-expert task duration and reports the duration at which the curve crosses 50% (and 80%) success. Its published limitations are as instructive as its results: METR states that measurements above a certain horizon are unreliable with the current task suite, and runs each model repeatedly on each task rather than once.

- <https://metr.org/time-horizons/> and <https://metr.org/blog/2026-1-29-time-horizon-1-1/>

**Load-bearing consequence.** Two practices worth generalising: **report the reliability ceiling of your own instrument**, and **repeat runs by default**. MQ-EVA requires both of any evaluation it assesses, and applies both to evaluations it conducts.

---

## 5. Vendor evaluation material

System cards, preparedness and frontier-safety framework reports, and vendor benchmark disclosures are a legitimate and often high-quality *input*. They are not independent evidence, for the structural reason that the party producing the result selects the benchmark, the configuration, the elicitation effort, the baseline, and what is published.

MQ-EVA therefore treats vendor evaluation material as **E1 Documentation** at best on its own. It rises no higher without artifacts (E2) or independent reproduction (E3), no matter how detailed the document is or how reputable the publisher.

This is not an accusation of bad faith. It is the ordinary meaning of independence, and it applies to Maple Quanta as much as to anyone else: an evaluation Maple Quanta conducts is not independent of Maple Quanta.

---

## 6. Gap analysis — what is not covered by existing guidance

Synthesising the above, six gaps recur. Each maps to a component of MQ-EVA.

| # | Gap | What exists | What is missing | MQ-EVA component |
| --- | --- | --- | --- | --- |
| 1 | **Assessing someone else's evaluation** | AI RMF, ISO/IEC 42001, 42005 tell you to evaluate and to manage risk | No method for auditing an evaluation already produced by another party and now being used to justify a decision | Whole framework; Phases 1–3 |
| 2 | **Disclosure without adjudication** | CAISI states what evaluators should disclose | No instrument for grading a disclosure that is partial, and no opinion on whether the claim survives | Evaluation Disclosure Sheet; Evidence Coverage |
| 3 | **Laboratory vs operational divergence** | ARIA identifies the problem; NAAIMES notes system-level testing in realistic environments | No standard method for measuring the divergence for a specific deployment under a specific organisation's controls | Production Realism; **Production Evaluation Gap** |
| 4 | **Aggregate scores hiding severe failures** | ISO/IEC 25059 supplies quality vocabulary; TS 4213 supplies classification metrics | No requirement to report failure severity, detectability, and reversibility alongside accuracy | Failure Characterisation; **MCEF**; Failure Exposure Profile |
| 5 | **Independence treated as binary** | ISO/IEC 42006 governs certification bodies; safe-harbour literature analyses access | No practical grading of evaluator independence for ordinary enterprise and government procurement | Evaluation Independence dimension |
| 6 | **Trustworthiness of the evaluation environment itself** | AITE sequesters data; agentic benchmark incidents show grader manipulation is real | No general assurance question asking whether the environment that produced the number was itself sound | **Evaluation Environment Integrity** dimension |

---

## 7. Position

The research supports a narrow and defensible position, and MQ-EVA is deliberately confined to it.

There is substantial and improving official work on **how to evaluate AI well** — NIST's TEVV programme and its AITE and TEVV-Athlon work, CAISI's disclosure guidance, the international network's best practice, and the ISO/IEC management and quality standards. There is a large and rapidly growing research literature on **how evaluations go wrong** — construct validity, contamination, statistical fragility, elicitation sensitivity, and grader manipulation.

There is very little on **how an organisation that must make a decision this quarter should determine whether the specific evaluation evidence in front of it is strong enough to justify that specific decision.**

That is the question MQ-EVA answers, and it is the only question it claims to answer.

---

## Citation classification of this document

Sections 1–3 are **GG/PS/DS** as marked, verified against primary sources in August 2026. Section 4 is **AR**. Section 5 is a statement of how **VE** material is treated. Sections 6–7 are **MQ** — Maple Quanta's own analysis and position, not the position of any standards body or government.

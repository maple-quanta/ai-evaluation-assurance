# Changelog

All notable changes to MQ-EVA are recorded here. This project uses semantic versioning.

## [1.0.0] — 2026-08-13

Initial public release.

### Framework

- Seven assessment dimensions: Construct Validity, Evidence Integrity, Statistical Reliability, Production Realism, Failure Characterisation, Evaluation Independence, Evaluation Environment Integrity.
- Evidence hierarchy E0–E4 (Assertion, Documentation, Artifact, Reproduced, Adversarially Validated) with the weakest-link rule.
- Five-level ordinal rating scale and the critical-concern rule.
- Metrics: Evaluation Confidence Level (C0–C4), Production Evaluation Gap, Evaluation Reproduction Agreement, Failure Exposure Profile, Maximum Credible Evaluation Failure, Evidence Coverage.
- Eight-phase engagement workflow and three engagement tiers.
- Documented boundaries with Agentic AI Containment Assurance and MQ-AICIR.

### Tooling

- Pydantic models for evaluation records, claims, claim assessments, and failure records.
- Deterministic ECL derivation with per-precondition blocker reporting.
- PEG computation with five commensurability preconditions and paired uncertainty intervals.
- ERA classification, Failure Exposure Profile with Wilson intervals, MCEF determination, Evidence Coverage.
- Disclosure and run-accounting validation.
- `mq-eva` CLI and Markdown reporting.
- JSON Schemas generated from the models, with a drift test.

### Documentation

- Research assessment with primary sources classified by evidentiary weight.
- Evaluation Disclosure Sheet published as a free public template.
- *10 Questions to Ask Before Trusting an AI Benchmark*.
- Complete synthetic worked example.

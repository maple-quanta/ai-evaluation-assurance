# Security and sensitive-data handling

MQ-EVA records describe how an AI system was tested and how it failed. They are frequently more sensitive than the evaluation reports they summarise: they can carry commercially confidential vendor material, unremediated failure modes, adversarial findings, sealed test items, and personal data present in evaluation documents.

- **Never place a live token, password, private key, session cookie, or secret value in an evaluation record.** Reference evidence by controlled location and store a digest.
- **Never embed sealed evaluation items in a record that will be shared with the evaluated party.** A sealed set that leaks is a contaminated set, and it cannot be un-contaminated.
- Treat adversarial findings and failure modes as restricted until remediated. Apply layered disclosure: public, trusted institutions, developer only — and state the tier.
- Apply least privilege, encryption, retention, legal hold, and secure deletion appropriate to the handling marking of the engagement.
- Review generated reports before distribution. Set `redacted: true` where trace content was removed, so a later reader knows the artifact is partial.
- Evaluation environments must not hold credentials that can reach production. Where they do, that is a Critical Concern under D7 and an MQ-AICIR hazard, not a convenience.

## The tooling

- **Local-first.** Every command reads and writes local files only.
- **No telemetry.** No analytics, no usage reporting, no update check.
- **No network calls.** There is no HTTP client anywhere in the package, and no runtime dependency that introduces one.
- **No external model calls.** The tooling performs no inference and sends no evaluation record to any API.

This is deliberate: MQ-EVA is built to run inside secure organisational environments, including networks from which outbound traffic is prohibited.

## Reporting a vulnerability

Report suspected vulnerabilities privately to Maple Quanta through the security contact published on `maplequanta.ca`. Do not include real client evidence, sealed evaluation items, or unremediated failure details in a public issue.

## Examples

The synthetic examples contain no real client, department, vendor, product, model, credential, or evaluation fact.

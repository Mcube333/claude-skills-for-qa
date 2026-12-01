# Coverage ledger and risk register templates

Use alongside `templates/knowledge-pack.md`: the ledger goes in `00-summary.md` (or its own file) and the register in `06-risks-and-gaps.md`.

## Analysis coverage ledger
| Subsystem | Analysed | Sampled | Excluded (and why) | Evidence depth | Confidence | Deferred work |
|---|---|---|---|---|---|---|

Also list: file categories skipped (generated, vendored, binary), unavailable or unsupported sources, and questions
needing runtime validation. End with an overall coverage statement in words. No numeric coverage percentage unless
a defensible denominator and measurement method exist. Never assume an uninspected module behaves like an inspected one.

## Risk register
| ID | Risk | Affected area | Likelihood | Impact | Severity | Evidence / confidence | Mitigation | Validation owner |
|---|---|---|---|---|---|---|---|---|

Severity scale: Critical / High / Medium / Low, with a one-line rationale. Use `Unknown` for likelihood when there is no evidence.

## Optional per-document index
For large engagements, split the pack further (overview, tech stack, repository map, architecture, components, API and
integrations, data, flows, security, environments, CI/CD, QA, test strategy, risks, coverage, open questions). Each
document carries: generated date, repository revision if known, scope, confidence legend, limitations. Mark sections
`NOT APPLICABLE` with a reason rather than inventing content.

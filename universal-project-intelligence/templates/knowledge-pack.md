# Knowledge pack template (Phase 1 output)

Write to a folder outside the analysed repo by default (ask the user; e.g. a sibling `<repo>-intelligence/`), or to `docs/project-intelligence/` inside the repo only if the user chooses it. New files only. Split into files if long; keep each readable in minutes.

```
<output-folder>/
  00-summary.md          executive summary, coverage statement, top risks, unknowns, Phase 2 recommendation
  01-system-map.md       components, services, responsibilities, integrations, environments
  02-build-run-test.md   install, run locally, run each test suite (marked VERIFIED/UNVERIFIED)
  03-apis-and-data.md    APIs, schemas, data stores, key entities, events
  04-business-flows.md   critical journeys traced through code
  05-test-landscape.md   test layers table, CI behaviour, maturity checklist
  06-risks-and-gaps.md   risk register, testability issues, security notes (no secret values)
  07-open-questions.md   things to confirm with the team
```

## 00-summary.md
- What the product does (2-3 lines)
- Tech stack (with confidence)
- How it is tested today (one paragraph)
- Top 5 risks for quality
- Coverage of this analysis: analysed / sampled / excluded / inaccessible
- Recommendation: keep / extend / introduce automation; stack; first three things to automate

## Finding format (use everywhere)
| Finding | Confidence | Evidence (path:lines / symbol) | QA impact | Still to validate |

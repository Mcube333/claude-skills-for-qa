# QA and testability assessment

## Test landscape (record with evidence)
| Layer | Tools found | Location | Approx. size | Runs in CI? | Notes |
|---|---|---|---|---|---|
| Unit | | | | | |
| Component / integration | | | | | |
| API / contract | | | | | |
| UI / E2E (web) | | | | | |
| Mobile | | | | | |
| Performance | | | | | |
| Security / accessibility | | | | | |

Count files or test functions where possible; never invent coverage percentages.

## Maturity checklist
- Tests run in CI on every PR? Required to merge?
- Test data: created by tests, seeded, or shared static accounts? Cleanup?
- Environments: local, dev, staging; stable? Production-like data?
- Parallelism and isolation; known flaky tests (quarantine lists, retries, skip annotations)?
- Locator strategy (test IDs, roles) and Page/Screen Objects?
- Reporting (Allure, HTML, JUnit XML) and failure evidence (screenshots, traces, logs)?
- Secrets handling in tests (env vars, vaults) vs hardcoded?
- Contract tests between services/clients? Mocking of third parties?
- Analytics/tracking and PII checks?
- Accessibility, performance, security checks?

## Testability signals
Positive: stable `data-testid`/accessibility attributes, API for test data setup, feature flags controllable per test, seedable databases, health endpoints, deterministic time/IDs.
Negative: no test hooks, heavy third-party UI (iframes, captchas), shared mutable environments, time-dependent logic without injection, no API for setup.

## Risk register
For each critical journey: what could break, impact, current coverage (with evidence), gap, recommended test level (unit/API/UI/contract/perf).

## Recommendation for Phase 2
Keep / extend / introduce a framework; which stack (per `stack-catalogue.md`); first 3 things to automate; what to fix first (e.g. flaky suite, missing CI gate).

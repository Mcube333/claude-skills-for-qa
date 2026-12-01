# Stack-neutral framework blueprint

Define folders by **role**, then name them the way the chosen stack expects. Keep this structure for every new module.

## Roles and their names per stack

| Role | Purpose | Playwright+Cucumber (TS) | Playwright Test (TS) | Java (TestNG/JUnit + Selenium/Playwright/REST Assured) | Python (pytest / Behave) | .NET (NUnit + Reqnroll) |
|---|---|---|---|---|---|---|
| Scenarios / specs | Business-readable tests | `features/*.feature` | `tests/*.spec.ts` | `src/test/java/.../tests` or `src/test/resources/features` | `tests/test_*.py` / `features/*.feature` | `Features/*.feature` |
| Step glue | Maps spec steps to actions (BDD only) | `step-definitions/` | n/a | `.../steps` | `features/steps/` | `StepDefinitions/` |
| Test lifecycle | Setup/teardown, shared per-test state | `support/world.ts`, `support/hooks.ts` | fixtures (`test.extend`) | base test class, listeners, `@Before/@After` | `conftest.py` fixtures / `environment.py` | Hooks, ScenarioContext |
| Page / screen objects | All locators and UI actions | `pages/` | `pages/` | `.../pages` or `.../screens` | `pages/` | `Pages/` |
| API clients | Typed wrappers per service | `api/` | `api/` | `.../api` | `api/` | `Api/` |
| Utilities | Waits, data builders, assertions, storage state | `utils/` | `utils/` | `.../utils` | `utils/` | `Utils/` |
| Test data | JSON/CSV/YAML, builders; no hardcoding | `test-data/` | `test-data/` | `src/test/resources/testdata` | `test_data/` | `TestData/` |
| Environment config | Per-env values; secrets from env vars | `config/` + `.env*` | `config/` + `.env*` | `config/*.properties` + env vars | `config/` + `.env*` | `appsettings.*.json` + env vars |
| Saved sessions | Storage state / cookies for logged-in modules | `auth/` | `.auth/` | `target/auth` or `auth/` | `auth/` | `Auth/` |
| Reports | Generated, never committed | `reports/` | `playwright-report/` | `target/allure-results` | `reports/` | `TestResults/` |
| CI | Pipelines | `.github/workflows`, `Jenkinsfile` | same | same | same | same + `azure-pipelines.yml` |

Rule: when using a BDD layer, the BDD lifecycle (World/Hooks, context injection) replaces the runner's own fixture system; do not mix both.

## Architecture rules (all stacks)
1. Specs read like business behaviour; BDD scenarios in Given/When/Then that a non-engineer understands.
2. Step glue and tests stay thin: they call page objects, API clients and helpers. No locators, no business logic in steps.
3. Page/Screen Object Model is mandatory for UI: one class per page or screen; locators exist only there.
4. Locator priority: test IDs and accessibility roles/labels first; CSS next; XPath only when nothing else works.
5. Explicit, condition-based waits only (or the tool's auto-waiting). No fixed sleeps.
6. Each test is independent: its own data and session; no ordering dependencies; safe to run in parallel.
7. All test data in the test-data folder or created via API/builders; no hardcoded credentials, URLs or expected values in tests.
8. Environment selected by variable/profile, never by editing code. Secrets only from environment variables or CI secret stores.
9. Strict typing where the language supports it (TypeScript strict, no `any` without a comment; typed Java/C#; type hints in Python).
10. Single responsibility and reuse: utilities and page objects are written for the next module too, not one-off.
11. Tagging/grouping strategy: `smoke`, `regression`, `negative`, `validation`, `security`, `boundary` (plus `api`, `ui`, `mobile` as needed).
12. Failure evidence attached automatically: screenshot (and trace/video where supported) on failure only; logs and request IDs for API failures.

## Saved-session (storage state) policy
- Provide one reusable utility to save and load an authenticated session (Playwright storageState, Selenium cookies, API token cache).
- Do **not** use it in tests whose purpose is login/authentication itself.
- Do use it for modules that assume a logged-in user, so login is not repeated in every suite.
- Session files are generated, git-ignored, and refreshed when expired.

## .gitignore checklist
Dependencies (`node_modules/`, `.venv/`, `target/`, `bin/`, `obj/`), reports and results (`reports/`, `allure-results/`,
`allure-report/`, `test-results/`, `playwright-report/`, `TestResults/`), environment files with values (`.env`, `.env.*`
except `.env.example`), saved sessions (`auth/*.json`, `.auth/`), IDE folders, OS files, logs, screenshots/videos.
Commit an `.env.example` with variable names and dummy values only.

## Timeouts and retries
Configure once, centrally (runner config and BDD config). Retries exist only to surface flakiness: a test that passes
only on retry is reported as **flaky**, never counted as stable. Per-test overrides need a comment explaining why. This central policy is allowed; raising a timeout or adding retries to get past one failing test is not (`failure-policy.md`).

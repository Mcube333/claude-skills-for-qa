# Build prompt template (fresh framework for one module)

Fill the inputs and give this to the agent together with the skill. Planning is shown first unless you write "skip planning".

---

You are acting as a Senior QA Automation Architect. Build an enterprise-grade test automation framework and automate
the module below, end to end.

## Inputs
- Application: <URL or API base URL / app build>
- Module to automate: <e.g. Login>
- Platform: <web | API | Android | iOS>
- Stack: <e.g. Playwright + Cucumber + TypeScript | Selenium + TestNG + Java | pytest + Playwright | "choose per stack-catalogue.md">
- Reporting: <HTML + Allure>
- CI: <GitHub Actions and/or Jenkins | GitLab CI | Azure DevOps>
- Environments: <dev / staging / prod>
- Credentials: provided via <.env file | CI secrets> (names: <APP_USERNAME, APP_PASSWORD>)

## Phase 1 - Analysis
Open the application yourself, inspect the module, discover locators/elements/behaviours, and identify meaningful
scenarios. Do not ask for locators, selectors or scenarios.

## Phase 2 - Framework setup
Initialise the project; install dependencies; create the folder structure per the framework blueprint for this stack;
configure strict typing, environment selection, tags, parallel runs, central timeouts/retries, screenshots/video/trace on
failure, HTML + Allure reporting; build a reusable saved-session utility (not used by login tests); write `.gitignore`
and `.env.example`; write `CLAUDE.md`/`AGENTS.md` from the standing-rules template; add the CI pipelines (triggers, same
command as local, tag/env parameters, secrets from the CI store, reports archived even on failure, build fails on test failure).

## Phase 3 - Architecture standards
Follow the blueprint's architecture rules: business-readable specs, thin steps, page objects, shared per-test state via the
stack's lifecycle mechanism, reusable helpers, centralized data, tagging, type safety, no secrets in git.

## Phase 4 - Coverage
Positive, negative, validation, UI checks, security (no hint which field was wrong, no sensitive data in page source),
boundary (max length, special characters), error handling (network/timeout simulation if feasible). Use data-driven
tables where the flow repeats.

## Phase 5 - Execution and stabilization
Run everything; fix failures at the root cause under the failure policy (no weakening tests); stop and report suspected
product defects; re-run until stable without relying on retries; generate the final report; lint/dry-run CI files and
confirm they run the same command as local.

## Phase 6 - Deliverable summary
Architecture folder by folder; every file and its purpose; how to run by tag and environment; how the saved-session utility
works for future modules; what `.gitignore` excludes and why; how each CI pipeline runs and where to see results; results
summary with any flaky tests and suspected defects; show the full diff before committing.

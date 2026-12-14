# Phase 2: Build or extend automation

Inputs: the knowledge pack from Phase 1 (or a quick discovery if none), the target app/module, the platform(s),
and any team conventions. For a fully specified new build, the user can fill `templates/build-prompt.md`.

## Step 0: Plan and approval
Present a short plan: chosen stack (with reason, per `stack-catalogue.md`), folder layout (per
`framework-blueprint.md`), dependencies to install, files to create, CI tool(s), scenario list headline, and
anything that needs credentials or environments. Wait for approval unless the user said to skip planning.

## Step 1: Analyse the target
- Open the application (or read the API spec) yourself; discover elements, locators, flows and behaviours.
- Do not ask the user for locators, selectors or scenarios; propose them.
- Note testability problems (missing test IDs, captchas, unstable data) and propose fixes or workarounds.

## Step 2: Set up the framework
1. Initialise the project in the chosen language (or extend the existing one).
2. Install the runner, automation library, BDD layer (if chosen), reporting, and typing/lint tools, pinned to stable versions.
3. Create the folders and base classes from the blueprint: lifecycle (hooks/fixtures/base test), page/screen object base, API client base, utilities (waits, data, assertions, saved session), config loader.
4. Configure: strict typing, path aliases (where supported), environment selection (dev/staging/prod via env files or profiles), tags/groups, parallel execution, central timeouts and retries, screenshot/trace/video on failure, HTML + Allure (or the team's) reporting.
5. Build the saved-session utility as infrastructure; do not use it for login tests.
6. Write `.gitignore` (blueprint checklist) and `.env.example`.
7. Write the standing rules file from `templates/standing-rules.md` as `CLAUDE.md` and `AGENTS.md`, filled in for this stack.
8. Add CI pipelines per `ci-pipelines.md`.

## Step 3: Design coverage
For the target functionality, write scenarios covering, where relevant:
- Positive (happy path), negative (invalid input/credentials), validation (empty/required fields, messages)
- UI checks (elements, labels, placeholders, states) when UI is in scope
- Security (error messages don't reveal which field was wrong, no sensitive data in page source or storage, no secrets in URLs)
- Boundary (max length, special characters, Unicode)
- Error handling (network failure, timeouts, server errors) via request interception or API mocking where the tool supports it
- Accessibility basics (labels, focus order) when in scope
Use data-driven tables/parametrisation (Scenario Outline + Examples, DataProvider, `pytest.mark.parametrize`) where the same flow repeats with different data. Tag every scenario.

## Step 4: Implement
Follow the architecture pattern named in `CLAUDE.md`/`AGENTS.md` (POM, Screenplay, API-only, or the team's existing pattern). Keep steps/tests thin; keep locators/endpoints out of test bodies; data only in test-data; no secrets in code. Use prefixed synthetic data and teardown cleanup when targeting shared Staging/QA.

## Step 5: Execute and stabilize
1. Run the full suite.
2. For each failure, classify: script defect (locator, wait, data, logic) → fix the root cause; environment/data issue → fix setup or document; **suspected product defect → stop and report** with evidence (per `failure-policy.md`).
3. Re-run until stable: the full suite passes on consecutive runs without relying on retries. Record any test that passed only on retry as flaky.
4. Generate the report with failure evidence from stabilization.
5. Validate CI files: lint/dry-run where tooling allows (`actionlint`, Jenkins linter, `gitlab-ci` lint) and confirm CI runs the same command as local.

## Step 6: Deliverable summary
- Architecture, folder by folder, and what each file does.
- How to run: all tests, by tag, by environment, in parallel (exact commands).
- How the saved-session utility works and how future modules use it.
- What `.gitignore` excludes and why.
- How each CI pipeline runs, its triggers, parameters, secrets used (names only), and where to see reports.
- Results: scenarios count by tag, pass/fail, flaky list, suspected defects, known limitations.
- Run `python scripts/check_mechanical_rules.py` on changed files/diff, show the full diff, and wait for approval before committing.

## Extending an existing framework (instead of a new build)
Skip set-up steps that already exist. Reuse existing base classes, page objects, data and CI. Match the existing style
even if you would design it differently; propose refactors separately rather than mixing them into feature work.

# Standing rules template (save as CLAUDE.md and AGENTS.md)

Fill every `<placeholder>` for the chosen stack, delete sections that don't apply, and keep it under ~250 lines.
The same content in `AGENTS.md` lets Codex, Cursor, Gemini CLI, Antigravity and other agents follow the rules.

---

# Project rules for <project name> test automation

Read this before any task. Apply these conventions automatically; do not ask the user to repeat them.

## Project overview
- Framework type: <BDD with Gherkin | plain test runner>
- Architecture pattern: <Page Object Model (POM) | Screenplay | API-only / Service Layer | Team's existing pattern>
- Stack: <e.g. Playwright + Cucumber + TypeScript | Selenium + TestNG + Java | pytest + Playwright + Python>
- Scope: <web UI | API | mobile | performance>
- Target environment: <Shared Staging/QA (default) | Local / Docker>
- Reporting: <HTML + Allure>
- CI: <GitHub Actions | Jenkins | GitLab CI | Azure DevOps>

## Folder structure (do not deviate)
<paste the role -> folder table for this stack from framework-blueprint.md>
New modules follow the same structure. Never create ad-hoc folders without explicit instruction.

## Architecture rules
1. Specs in clear business language<; Gherkin Given/When/Then readable by non-technical stakeholders>.
2. Steps/tests stay thin: they call <page objects / Screenplay tasks & questions / API service clients> and helpers; no raw locators or business rules in test bodies.
3. Follow the named architecture pattern (<POM: one class per page/screen, locators only there | Screenplay: Tasks, Actions, Questions, Abilities | API-only: service-layer clients + schema/contract validators | Team's existing pattern: match repo conventions>).
4. Locators (when UI is in scope): test IDs and accessibility roles first, CSS next, XPath last.
5. Shared per-test state via <World + Hooks | fixtures | base class + listeners | conftest fixtures>. <If BDD: do not use the runner's native fixture system.>
6. Lifecycle: before each test/scenario <launch browser/context/page | create driver | create API client>; after: close it and capture evidence on failure.
7. All test data in <test-data folder>; no hardcoded credentials, URLs or expected values in tests or specs.
8. Tags: @smoke, @regression, @negative, @validation, @security, @boundary <+ project tags>.
9. Strict typing: <TypeScript strict, no `any` without a comment | Java types | Python type hints>.
10. Single responsibility; write reusable code for the next module, not one-off code.

## Saved-session policy
- A reusable saved-session utility lives in <utils folder>.
- Never use it in tests that test login/authentication itself.
- Use it for modules that assume a logged-in user.

## Environment and configuration
- Environment values live in <.env / .env.staging / .env.prod | config files + env vars>; never in code.
- Select the environment with <ENV variable | profile flag>, never by editing code.
- Timeouts and retries are configured centrally in <runner config>; per-test overrides need a comment.
- Shared Staging/QA (default): prefix synthetic test data with run IDs, clean up created records in teardown, cap parallel workers to avoid overloading shared services, and route notifications/payments to test sinks. Local/Docker runs may use higher concurrency without cleanup if ephemeral.

## Reporting and failure evidence
- Screenshot on failure attached to the report automatically; <trace/video> on failure only.
- A test that passes only on retry is flaky: report it, never count it as stable.

## How a failure may be fixed (critical)
- Fix the root cause in test code, data or setup (or application code only when asked).
- Never make a test pass by loosening/removing assertions, changing expected values, adding fixed waits, per-test timeouts or retries, or skipping/disabling tests.
- If a failure looks like a real product defect: stop, report it with evidence, and ask before proceeding.

## Ticket data handling
- From tickets, use only the requirement, acceptance criteria and relevant technical comments.
- Never put reporter/assignee names, emails or other personal data in commits, PRs, code comments, logs or reports. Use ticket IDs only (e.g. <ABC-1234>).

## Ticket workflow
1. Read the ticket; summarise requirement and acceptance criteria.
2. Review existing related code before writing anything.
3. Propose a short plan (files to add/change) and wait for approval, unless told to skip planning.
4. Implement following these rules.
5. Run the relevant tests plus the regression scope.
6. On failure: diagnose, fix the root cause, re-run; repeat until stable.
7. Generate/update the report.
8. Run `python scripts/check_mechanical_rules.py` on changed files/diff; fix any mechanical violations.
9. Show the full diff for review.
10. Commit with the ticket ID only.

## Never ask the user for
Locators or selectors (inspect the app), framework structure (defined above), test scenarios (propose them), implementation details covered here.

## Definition of done
- Code follows these rules.
- New/updated tests pass consistently; no tests that pass only on retry.
- Report generated, with evidence for failures seen during stabilization.
- Diff shown and approved.
- No secrets or personal data in code, commits, PRs or logs.
- Suspected product defects reported, not hidden.

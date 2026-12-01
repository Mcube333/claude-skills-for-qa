# Worked example: OrangeHRM login, Playwright + Cucumber + TypeScript

This example shows Phase 2 end to end for one stack: a filled build prompt and the resulting standing rules
(CLAUDE.md / AGENTS.md). Use it as a reference for depth and wording; for other stacks, map the roles with
`references/framework-blueprint.md`.

## 1. Filled build prompt

- Application: `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login` (public demo)
- Module: Login
- Platform: web
- Stack: Playwright + @cucumber/cucumber + TypeScript (ts-node), multiple-cucumber-html-reporter + Allure
- CI: GitHub Actions (`.github/workflows/playwright-tests.yml`) and Jenkins (`Jenkinsfile`)
- Environments: dev / staging / prod via `.env`, `.env.staging`, `.env.prod`; `.env.example` committed
- Credentials: the demo shows its own test credentials on the login page; they still go in `.env`/CI secrets, never in code

Phases as in `templates/build-prompt.md`. Example-specific expectations:
- Cucumber profiles for tags, parallel execution and retries; Playwright and Cucumber timeouts configured centrally.
- Screenshot (and video) on failure attached to the HTML/Allure report via hooks.
- Storage-state utility in `/utils` saving to `/auth`, built for future modules (Dashboard, Admin, Leave), **not** used by the login scenarios.
- GitHub Actions: push and pull_request on main/develop; Node + dependencies + browsers; `@smoke` on PRs, full suite on main; report uploaded as an artifact; fails on test failure; secrets from GitHub Secrets.
- Jenkins (declarative): Checkout → Install Dependencies → Run Tests → Generate Report → Publish Report → Notify; credentials binding; parameters for TAG and ENV; reports archived in `post { always }`; build fails on test failure.

## 2. Folder structure

```
/features                feature files (one per module/ticket)
/step-definitions        thin step implementations
/support                 world.ts (Custom World), hooks.ts (lifecycle, evidence on failure)
/pages                   page objects (all locators and actions)
/utils                   wait, data, assertion and storage-state helpers
/test-data               JSON/CSV test data
/config                  environment config loader
/auth                    saved storage-state files (git-ignored)
/reports                 generated reports (git-ignored)
/.github/workflows       playwright-tests.yml
/Jenkinsfile
/cucumber.js  /tsconfig.json  /playwright.config.ts
/.env  /.env.staging  /.env.prod  /.env.example  /.gitignore
```

Note: in a Cucumber framework the Custom World + Hooks replace Playwright's `test.extend` fixtures; do not mix them.

## 3. Coverage designed for login

| Area | Examples | Tags |
|---|---|---|
| Positive | valid credentials land on Dashboard; logout returns to login | @smoke @regression |
| Negative | wrong password, unknown user, both wrong (Scenario Outline) | @negative @regression |
| Validation | empty username, empty password, both empty: "Required" messages per field | @validation |
| UI | logo, labels, placeholders, Forgot password link, button state | @regression |
| Security | same generic error for wrong user vs wrong password; password field masked; no credentials in page source, URL or local storage | @security |
| Boundary | very long inputs, special characters, Unicode, leading/trailing spaces (Scenario Outline) | @boundary |
| Error handling | network failure / slow response on login request via route interception, user sees an error and no crash | @negative |

## 4. Standing rules produced (CLAUDE.md / AGENTS.md)

The project's rules file is `templates/standing-rules.md` filled for this stack:
- Stack line: Playwright + Cucumber + TypeScript; reporting HTML + Allure; CI Jenkins / GitHub Actions.
- Folder table: the structure above.
- Lifecycle: Custom World (`support/world.ts`) holds browser, context, page and test data; Hooks (`support/hooks.ts`) launch per scenario and capture screenshot/video on failure; Playwright `test.extend` is not used.
- Typing: TypeScript strict mode; no `any` without a comment.
- Storage state: never for login tests; always for already-logged-in modules (Dashboard, Admin, Leave Management).
- Environment: `.env*` files; selection by environment variable or Cucumber profile.
- Failure policy, ticket data handling, 9-step ticket workflow, "never ask for", Definition of Done: as in the template.

## 5. Two decisions made explicit in this example
- **Planning:** the original brief asked to proceed without pausing, while the standing rules require a plan first. Resolution: plan-first is the default; for the initial build the user may say "skip planning".
- **Retries:** retries are configured centrally (Cucumber and Playwright) only to surface flakiness; a scenario that passes only on retry is reported as flaky and does not meet the Definition of Done.

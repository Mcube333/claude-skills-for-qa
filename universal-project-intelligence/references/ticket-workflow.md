# Phase 3: Ticket delivery workflow

Applies to every ticket once a framework exists. The standing rules file (`CLAUDE.md`/`AGENTS.md`) in the repo is the
source of truth for conventions; this is the default sequence.

1. **Read the ticket** (via the tracker integration or pasted text). Extract only the functional requirement, acceptance criteria and relevant technical comments. Never copy names, emails or other personal data. Refer to it by ID only.
2. **Summarise** the requirement and acceptance criteria in a few lines; list open questions.
3. **Review existing code**: related page objects/Screenplay tasks, API clients, steps, data and tests. Reuse before creating.
4. **Scope regression**: if `regression-scope-planner` is available, use it; otherwise, trace changed modules/APIs/shared helpers to list must-test vs should-test existing scenarios.
5. **Design tests**: map each acceptance criterion to scenarios (positive, negative, validation, boundary, security as relevant). For large or unclear tickets, use `prd-to-test-cases` if available; otherwise, list assumptions and edge cases inline before coding.
6. **Plan**: files to add/change, commands to run, target environment (shared Staging/QA data isolation & concurrency vs local/Docker). Wait for approval unless told to skip planning.
7. **Implement** following the blueprint and architecture rules.
8. **Run** the new tests plus the regression scope.
9. **Stabilize** under `failure-policy.md`:
   - Script/locator/data/timing defect → fix root cause, re-run.
   - Intermittent failure → investigate (`flaky-test-debugger` if available; otherwise, compare failure traces/logs across 3+ runs for timing, shared state, or data races); do not hide it with waits or retries.
   - **Suspected product defect → stop**, collect evidence (screenshot, trace, request/response, steps), draft the defect (`bug-report-writer` if available; otherwise, include title, env, steps, expected vs actual, evidence), and ask how to proceed.
10. **Report**: generate/update the HTML/Allure report; summarise results, flaky tests, defects found.
11. **Mechanical check & diff**: run `python scripts/check_mechanical_rules.py` on changed files/diff, fix any violations, then show the full diff for review.
12. **Commit** after approval with a message like `ABC-123: add login lockout scenarios` (ticket ID, no personal data).

Done means: acceptance criteria covered, tests stable, regression scope passed (or failures explained), report generated,
diff approved, defects reported, no secrets or personal data anywhere.

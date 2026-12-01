# Phase 3: Ticket delivery workflow

Applies to every ticket once a framework exists. The standing rules file (`CLAUDE.md`/`AGENTS.md`) in the repo is the
source of truth for conventions; this is the default sequence.

1. **Read the ticket** (via the tracker integration or pasted text). Extract only the functional requirement, acceptance criteria and relevant technical comments. Never copy names, emails or other personal data. Refer to it by ID only.
2. **Summarise** the requirement and acceptance criteria in a few lines; list open questions.
3. **Review existing code**: related page objects, API clients, steps, data and tests. Reuse before creating.
4. **Scope regression**: if `regression-scope-planner` is available, use it to decide which existing tests to re-run for this change.
5. **Design tests**: map each acceptance criterion to scenarios (positive, negative, validation, boundary, security as relevant). For large or unclear tickets, use `prd-to-test-cases` if available.
6. **Plan**: files to add/change, commands to run. Wait for approval unless told to skip planning.
7. **Implement** following the blueprint and architecture rules.
8. **Run** the new tests plus the regression scope.
9. **Stabilize** under `failure-policy.md`:
   - Script/locator/data/timing defect → fix root cause, re-run.
   - Intermittent failure → investigate (use `flaky-test-debugger` if available); do not hide it with waits or retries.
   - **Suspected product defect → stop**, collect evidence (screenshot, trace, request/response, steps), draft the defect with `bug-report-writer` if available, and ask how to proceed.
10. **Report**: generate/update the HTML/Allure report; summarise results, flaky tests, defects found.
11. **Show the full diff** for review.
12. **Commit** after approval with a message like `ABC-123: add login lockout scenarios` (ticket ID, no personal data).

Done means: acceptance criteria covered, tests stable, regression scope passed (or failures explained), report generated,
diff approved, defects reported, no secrets or personal data anywhere.

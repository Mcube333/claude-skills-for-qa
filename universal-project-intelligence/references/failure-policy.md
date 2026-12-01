# How a failing test may be fixed (critical)

The purpose of a test is to catch problems. A change that makes a test stop catching a real problem is never a fix.

## Allowed
- Fix the root cause in the **test code**: wrong locator, missing wait for a real condition, wrong test data, broken setup/teardown, shared state between tests, wrong page-object logic.
- Fix the **test environment or data** setup (seed data, config), and document it.
- Fix **application code** only when the user has asked for that and the root cause is there (and say so explicitly).

## Not allowed (unless the user explicitly approves and it is documented)
- Loosening or removing an assertion, or asserting something weaker.
- Changing an expected value to match the actual (wrong) output.
- Adding fixed sleeps, raising a timeout, or adding retries as a way to get past a failing test (per-test or ad hoc).
  Timeouts and retries ARE allowed as documented, framework-level policy set centrally (see `framework-blueprint.md`, `ci-pipelines.md`), applied to all tests, not tuned to hide one failure.
- Skipping, disabling, commenting out, tagging-out or deleting a failing test.
- Catching and swallowing exceptions so the test cannot fail.
- Mocking away the behaviour under test.

## When the failure looks like a product defect
Stop. Report: what failed, steps to reproduce, expected vs actual (with the source of the expectation), evidence
(screenshot, trace, logs, request/response), environment and build. Ask how to proceed (raise a bug, mark as known issue
with approval, or continue with other work). Never silently weaken the test.

## Retries
Retries exist centrally (framework policy) to surface flakiness, not to make a failing test green. A test that passes only after a retry is **flaky**: report it by name,
investigate the cause, and do not count it as stable in the Definition of Done.

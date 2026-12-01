# Go / no-go rules (defaults; adapt to the team's exit criteria)

## Severity vs priority
- **Severity** = impact of the defect on users, money or data (Critical / Major / Minor / Trivial).
- **Priority** = urgency of the fix (P1-P4), a scheduling call by product/dev.
- **Severity governs go/no-go.** A Critical-severity bug blocks even if someone set a low priority; a
  high-priority cosmetic bug (e.g. brand typo) is fixed first but does not by itself block release.
- If the team tracks only priority, read P1 as Critical. "P1 cases" below means must-test test cases.

## No-go if any of these
- An open Critical or P1 product bug in scope
- Payment, pricing, checkout, login or data-integrity flows not executed
- Pass rate of must-test (P1) cases below 100% without an accepted exception. Blocked or not-run must-test cases count as not passed.
- Smoke suite failing on the release build
- Privacy issue open (PII leak, wrong data shown to another user)

## Flaky-pass thresholds (rules of thumb; set the team's own)
- Flaky passes (passed only on retry) above 5% of executed automated tests, or any flaky pass in a
  payment/login/data-integrity flow: **Go becomes Go with known issues** (name each flaky test and owner).
- Above 10%, or the same test flaky across consecutive runs on a must-test flow: **No-go** until it is
  triaged and re-run clean.

## Go with known issues if
- Only Major/P2 or lower bugs open, each with an owner and a named person who accepted it
- Coverage gaps are low-risk and written down
- Workarounds exist for the open issues and support is informed

## Go if
- No open product bugs above Minor/P3 in scope
- All planned must-test cases executed and passed
- Automation green, or failures explained as test/environment issues and covered manually

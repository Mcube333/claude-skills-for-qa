# Evidence and reporting

## Statuses

| Status | Meaning |
|---|---|
| PASS | Expected behaviour directly verified with sufficient evidence |
| FAIL | Observed behaviour contradicts expected, reproducible, evidenced |
| BLOCKED | Could not execute: env, access, dependency or data blocker (say which) |
| NOT_RUN | Not executed (say why) |
| INCONCLUSIVE | Evidence ambiguous or insufficient |
| NOT_APPLICABLE | Scenario does not apply (say why) |

Map to the team's tool statuses only when writing to that tool.

## Claim labels

FACT (directly observed, with source) · HYPOTHESIS (plausible, unproven) · ASSUMPTION
(taken as true to proceed) · RECOMMENDATION (suggested action).

## Result row

| ID | Scenario | Env / platform / build | Variant | Expected | Observed | Status | Evidence |
|---|---|---|---|---|---|---|---|

Evidence column: screenshot name, request id, trace id, Sentry issue, query + row count,
event name + timestamp. No secrets or raw PII.

## Triage note

```
Summary: <one line>
Verdict: Product bug | Test issue | Env | Config/flag | Third party | Cannot reproduce
Env / build / platform / variant:
Repro steps:
Expected / Actual:
Evidence:
  FACT: ...
  FACT: ...
Hypotheses (ranked):
  H1: ... (supports / against)
Next diagnostic step:
Recommended owner / severity:
```

### Worked example (filled triage note; illustrative values)

```
Summary: Coupon discount not applied on the order summary after the cart total changes (web)
Verdict: Product bug
Env / build / platform / variant: Staging | web build 2024.11.3 | Chrome (latest) | Variant B
Repro steps:
  1. Log in as the QA account with a cart worth 50.00.
  2. Apply coupon "SAVE10"; the discount row shows -5.00.
  3. Increase an item quantity so the total becomes 80.00.
Expected / Actual: Discount recalculated to -8.00 (PRD 4.2) / discount row still -5.00, total 75.00
Evidence:
  FACT: screenshot cart_after_qty.png shows -5.00 and 75.00 (staging, 14:02)
  FACT: POST /cart/recalculate response (request id <req-id>) returns discount 5.00, status 200
  FACT: read-only DB check of cart <cart-id>: discount_amount = 5.00, updated after the change
Hypotheses (ranked):
  H1: discount is cached per cart and not invalidated on quantity change (supports: stale value in API and DB; against: none)
  H2: percentage vs fixed-amount rule misconfigured for this coupon (against: coupon rule shows 10 percent)
Next diagnostic step: repeat with a second coupon and on mobile web to confirm scope
Recommended owner / severity: Cart/pricing backend | Major (wrong amount shown before payment)
```

## Bug draft

```
Title: [Platform][Area] <observable problem>
Environment: <env, build/app version, device/OS/browser>
Preconditions: <account role, flag/variant, data state>
Steps to reproduce:
1.
Expected result:
Actual result:
Evidence: <screenshots, request ids, logs, query>
Frequency: <always / n of m>
Severity / priority: <proposed>
Links: <story, epic, related defects>
```
Apply the team's Jira conventions (project, issue type, component, labels, epic link,
assignee) when known. Show the draft; file only after approval.

## Regression scope

```
Change: <PR / release>
Must-run smoke: <cases + reason>
Focused regression: <cases + reason>
Full regression recommended?: yes/no + reason
Not affected: <areas + reason>
Risks / unknowns:
```

## Release sign-off

```
Release: <name, build, commit>   Env: <env>   Date:
Platforms: <web/mweb/Android/iOS + versions>
Execution: PASS n · FAIL n · BLOCKED n · NOT_RUN n · INCONCLUSIVE n
Open defects: <id, severity, status, workaround>
Blocked / not-run coverage: <what and why>
Flags / rollout plan:
CI status / telemetry signals:
Risks:
Recommendation: GO | GO WITH RISKS | NO-GO  (human decision pending)
```

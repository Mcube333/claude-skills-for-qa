---
name: ab-experiment-qa
description: Plan and run QA for A/B tests, split tests and multivariate experiments, where users are bucketed into variants and compared - build the variant x platform x user-state test matrix, verify bucketing and stickiness, isolation, exposure and conversion analytics per variant, fallbacks, and how to pin variants for automation; then check results for sample ratio mismatch (SRM) and tracking gaps. Use this whenever the user mentions an experiment, A/B test, variants, control vs treatment, split test, bucketing, exposure event, or shares an experiment PRD/config and asks what to test. Not for a plain feature flag or on/off toggle with no variant comparison; use normal feature test cases for that.
---

# A/B Experiment QA

An experiment can fail in two ways: the feature is broken in one variant, or the experiment itself is
broken (wrong users bucketed, variants leaking into each other, exposure not tracked). The second kind
silently ruins weeks of data and the decision made from it, so it gets as much testing as the UI.

## Inputs
Experiment PRD or brief, variant definitions, targeting rules, allocation %, platforms, the flag/experiment
tool (LaunchDarkly, Optimizely, GrowthBook, Firebase, in-house), analytics spec (exposure and goal events).

## Workflow

1. **Summarise the experiment** in a table: variants and what differs, allocation, targeting (who is
   eligible), platforms, start/stop conditions, primary and guardrail metrics, exposure event.
2. **Build the test matrix.** Rows = variant x platform x user state. User states usually include:
   new vs returning, logged-in vs guest, eligible vs not eligible (targeting), and any state the
   feature depends on (empty cart, existing subscription, region). Prune combinations that cannot
   differ, and say what you pruned.
3. **Add experiment-mechanics tests** from `references/experiment-checks.md`: bucketing, stickiness
   across sessions/devices/login, isolation, exposure timing, fallback/default, kill switch, cache.
4. **Add analytics tests:** exposure fires once per user per experiment at the moment the user actually
   sees the variant (not on app start), carries the variant name, and goal events carry or can be joined
   to the variant. No PII in experiment payloads. Define "once per user per experiment": the unit is the
   bucketing unit (user ID, or the device/anonymous ID for guests), scoped to one experiment key, not to
   each screen view. Confirm in the PRD whether a new session may re-fire it; if so, analysis must dedupe
   to the first exposure. Re-opening the screen in the same session must not fire again.
5. **Automation plan:** how to force each variant (query param, header, cookie, flag override, test
   user allow-list), and keep automated tests deterministic by pinning variants. Never let automation
   traffic count in experiment results. Method: a dedicated test-user allow-list or ID prefix that the
   experiment tool and analytics pipeline both exclude, an internal-traffic flag/header on test
   requests, or a separate test environment/project; then verify by running automation and confirming
   zero rows in the experiment results.
6. **Post-launch checks (if the user shares data):** sample ratio mismatch (SRM, rule below), exposure
   count vs eligible users, variants with zero goal events, platform skew.

## Sample ratio mismatch (SRM) rule

Chi-square goodness-of-fit on exposed users per variant: `chi2 = sum((observed - expected)^2 / expected)`,
where `expected = total_exposed x planned_share`, degrees of freedom = variants - 1. Valid only when every
expected count is >= 5 (in practice experiments are far larger). **Alert when p < 0.001**; the usual
critical values are 10.83 (2 variants), 13.82 (3), 16.27 (4). Below that, treat the split as normal noise.

Example: planned 50/50, observed 5,200 vs 4,800 (total 10,000, expected 5,000 each):
chi2 = 200^2/5000 + 200^2/5000 = 16 > 10.83, p ~ 0.00006, so SRM: do not trust the results; look for
bucketing bugs, bot or test traffic, platform-specific exposure loss, or a variant that crashes before
exposure. A 50.5/49.5 split at 10,000 users (chi2 = 1) is fine. Run SRM per platform too.

Other mid-test hazards to check when the experiment is live:
- **Mutual exclusion / layers:** users in one experiment must not also enter a conflicting one;
  verify exclusion group membership and that the overlap stays empty.
- **Holdout:** users in the global holdout see no experiment and fire no exposure.
- **Ramp changes mid-test** (e.g. 10% to 50%): existing users keep their variant, only new users follow
  the new allocation; a changed split is a reason to analyse before and after the ramp separately,
  and SRM should be run per ramp stage.

## Output

```
## Experiment QA plan: <name>

Experiment summary: (table)
Test matrix: | # | Variant | Platform | User state | What to verify | Priority |
Experiment mechanics: | # | Check | How | Expected |
Analytics: | Event | When it should fire | Required attributes | Check |
Automation: <how to pin each variant; how test traffic is excluded>
Risks and open questions: ...
```

Offer the matrix as CSV for a test management tool. For a sample ratio check, show the calculation.

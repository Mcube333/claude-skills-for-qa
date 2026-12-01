# Question bank (topics and representative questions)

Use as a menu, not a script. Add follow-ups. Levels: [0] foundation, [1] junior automation, [2] SDET,
[3] senior SDET, [4] lead / architect / manager. Lines ending in "Listen for" give the minimum a good answer contains at that level; use them to keep scoring consistent.

## Testing fundamentals (start here for L0)
- [0] What is software testing and why is it needed? _Listen for: finding defects and building confidence in quality, reducing risk and cost; not just 'finding bugs'._
- [0] SDLC vs STLC; where does testing start?
- [0] Verification vs validation. _Listen for: building the product right (reviews, against spec) vs building the right product (running it, against user need)._
- [0] Functional vs non-functional testing; give examples of each.
- [0] Smoke vs sanity vs regression testing. _Listen for: smoke = build is testable, broad and shallow; sanity = narrow check after a fix; regression = old behaviour still works._
- [0] Black-box vs white-box vs grey-box testing.
- [0] Bug life cycle; who moves a bug between states?
- [0] Severity vs priority with an example where they differ. _Listen for: severity = impact, priority = urgency; a correct pair such as a typo in the brand name (low severity, high priority)._
- [0] What makes a good test case? Write 5 for a login page.
- [0] Equivalence partitioning and boundary value analysis with an example (age field 18-60). _Listen for: valid and invalid partitions; boundaries 17, 18, 60, 61 (and 19, 59)._
- [0] What do you do when a developer says "it works on my machine"?
- [1] Test plan vs test strategy. _Listen for: plan = scope, schedule, resources for one project; strategy = long-lived approach and standards._
- [1] Entry and exit criteria for a test cycle. _Listen for: concrete, measurable criteria (build stable, smoke passes; no open Critical bugs, pass-rate target)._
- [1] What would you automate first in a new project, and what would you keep manual? _Listen for: stable, repetitive, high-value paths first (smoke, API, regression); keep exploratory, usability and one-off checks manual; justifies by ROI._

## Programming basics (L0-L1)
- [0] Difference between a class and an object.
- [0] What is a loop? Write one that prints even numbers from 1 to 20.
- [0] Array vs list; when do you use a map/dictionary?
- [1] What is an exception? How do you handle one?
- [1] Read a value from a properties/config file.

## Java and OOP
- [1] Difference between `==` and `equals()`; why override `hashCode()` with `equals()`? _Listen for: reference vs value comparison; equal objects must have equal hash codes (HashMap/HashSet behaviour)._
- [1] `String` vs `StringBuilder` vs `StringBuffer`.
- [1] Checked vs unchecked exceptions; where do you use custom exceptions in a framework?
- [2] `HashMap` internals; what happens on collision; why is `ConcurrentHashMap` used in parallel tests? _Listen for: buckets, hashCode/equals, collision handling; HashMap is not thread-safe, ConcurrentHashMap is._
- [2] Explain `ThreadLocal` and why automation frameworks use it. _Listen for: one driver/session per thread so parallel tests do not share state; remember to remove() it._
- [2] Interface vs abstract class (Java 8+ default methods) with a framework example.
- [2] Streams: filter/map/collect example; when not to use streams.
- [3] Design patterns in test frameworks: Page Object, Factory, Singleton (and its risks in parallel runs), Builder for test data, Strategy for environments.
- [3] Immutability and records for test data; why it reduces flakiness.

## Web automation (Selenium / Playwright)
- [1] Locator strategy priority and why (ids, data-testid, accessibility roles, CSS vs XPath). _Listen for: stable ids/test ids and accessible roles first; XPath last and relative; avoids index and layout-based locators._
- [1] Implicit vs explicit vs fluent waits; why mixing them is a problem. _Listen for: explicit waits on a condition; mixing implicit and explicit gives unpredictable timeouts; no Thread.sleep._
- [2] Playwright auto-waiting and web-first assertions vs Selenium waits.
- [2] Handling iframes, multiple tabs, file upload/download, alerts, shadow DOM.
- [2] How do you run tests in parallel safely? (thread-local sessions, isolated data, no shared state) _Listen for: thread-local sessions, isolated data per test, no shared mutable state, independent tests._
- [2] Playwright browser vs context vs page; what is isolated where. _Listen for: context is the isolation unit (cookies/storage); pages live in a context; contexts are cheap._
- [3] Selenium Grid vs Playwright remote server vs cloud providers: trade-offs.
- [3] Network interception: mocking APIs, blocking third parties, asserting requests (analytics).

## Mobile (Appium)
- [1] Appium architecture (client, server, driver, UiAutomator2/XCUITest).
- [2] Native vs hybrid vs web app automation; switching contexts.
- [2] Gestures with W3C actions; scrolling to elements.
- [2] Real devices vs emulators vs cloud (LambdaTest/BrowserStack): when each.
- [3] Making mobile suites parallel and stable; app state reset strategies.

## API testing
- [1] Status codes you check and what each means for a test.
- [1] PUT vs PATCH vs POST; idempotency. _Listen for: PUT replaces (idempotent), PATCH partial update, POST creates; repeating an idempotent call leaves the same state._
- [2] REST Assured: request/response spec, schema validation, extracting values, chaining calls.
- [2] Positive, negative, boundary and contract tests for one endpoint.
- [2] Auth: tokens, refresh, testing expired/invalid tokens. _Listen for: tests for expired, invalid, missing and wrong-role tokens (401 vs 403); refresh flow._
- [3] Contract testing and backward compatibility for mobile clients. _Listen for: consumer-driven contracts, additive changes only, old app versions still work, versioning._
- [3] Testing async systems: webhooks, queues, eventual consistency. _Listen for: polling with timeout rather than sleeps, idempotency and duplicate delivery, ordering, dead-letter handling._

## Test frameworks and design
- [1] TestNG annotations order; groups; DataProvider; parallel attribute.
- [2] Retry analyzers: when helpful, when they hide bugs. _Listen for: retries only for known-transient failures, always reported as flaky, never to hide real bugs._
- [2] Reporting (Allure/Extent): what to attach on failure.
- [2] Config for multiple environments; secrets handling.
- [3] Design a framework from scratch for web + API + mobile: layers, modules, CI, reporting, data.
- [3] How do you measure automation value (coverage, defect leakage, time saved, flakiness rate)? _Listen for: several metrics (defect leakage, flakiness rate, run time, time saved) and their limits; not 'number of tests'._

## Test design and strategy
- [1] Equivalence partitioning, boundary values, decision tables, state transitions.
- [2] "How would you test a cart/checkout/payment page?" _Listen for: structured: functional, boundaries, state/payment failures, concurrency, security, analytics, platforms; prioritises by risk._
- [2] Risk-based regression selection for a release. _Listen for: maps change to impact, scores likelihood x impact, states what is skipped and why._
- [2] Testing A/B experiments and feature flags. _Listen for: every variant, sticky bucketing, exposure analytics, fallback if the flag service fails, test traffic excluded._
- [3] Shift-left: what QA does before code is written (PRD/design review).
- [3] Test pyramid vs reality; what you would not automate. _Listen for: more unit/API than UI, with reasons; admits trade-offs and what they would not automate._

## Flaky tests and debugging
- [2] A test passes locally, fails in CI. Walk through your investigation. _Listen for: systematic: logs/artifacts, environment/data/timing/parallelism differences, reproduces before fixing._
- [2] Common causes of flakiness and fixes for each. _Listen for: async waits, shared data/state, order dependence, environment, time; a fix per cause (not just retries)._
- [3] Quarantine policy and flakiness metrics.

## SQL and data
- [1] Joins (inner, left), GROUP BY with HAVING.
- [2] Find duplicates; second highest salary; records in A not in B. _Listen for: GROUP BY/HAVING; subquery, DENSE_RANK or LIMIT/OFFSET; handles ties and nulls._
- [2] Validate that order totals equal the sum of line items. _Listen for: JOIN + GROUP BY + HAVING; LEFT JOIN to catch orders with no lines; rounding tolerance._
- [3] Testing a data migration.

## CI/CD and DevOps
- [1] What runs on every PR vs nightly vs before release?
- [2] GitHub Actions/Jenkins pipeline for tests: matrix, caching, artifacts, secrets.
- [2] Docker for test runs: why, and what goes in the image.
- [3] Test environments and test data management at scale.

## Performance
- [2] Load vs stress vs spike vs soak testing.
- [2] p95/p99 latency; why averages mislead. _Listen for: percentiles show the tail users feel; averages hide outliers._
- [3] Setting SLO thresholds and making performance a CI gate.

## Analytics and privacy
- [2] How do you test analytics events? (spec, payloads, duplicates, naming) _Listen for: compares against a spec; checks names, attributes, timing, duplicates and no PII; uses network/debug capture._
- [2] What is PII and where can it leak in a product? _Listen for: identifies PII types; leaks via logs, analytics, URLs, error messages, AI prompts; masking and review._

## Testing AI features
- [2] How do you test a feature whose output is not deterministic (LLM, recommendations)? _Listen for: asserts properties, not exact text; reproducibility (seed, model version); multiple runs and pass rates._
- [3] Metrics and guardrails for AI features: accuracy, hallucination, safety, regression across model versions.

## Leadership and strategy (L3-L4)
- [3] How do you decide the test strategy for a new product area? _Listen for: starts from risk and users; test levels, tooling, environments, exit criteria; revisits with data._
- [3] How do you get developers to own quality without losing QA's role? _Listen for: shared ownership, quality in the definition of done, enablement and fast feedback; QA keeps strategy and risk view._
- [3] How do you mentor a junior who writes flaky tests?
- [4] How do you structure a QA team across many squads?
- [4] What quality metrics do you report to leadership, and which ones do you avoid? _Listen for: outcome metrics tied to business risk (escape rate, time to detect); explains misleading vanity metrics._
- [4] How do you calculate and present the ROI of test automation? _Listen for: costs vs saved time and escaped defects with stated assumptions; not just 'coverage'._
- [4] How do you hire SDETs? What do you look for in an interview?
- [4] A release you blocked turned out fine; the business is unhappy. What do you do? _Listen for: owns the call on information at the time, reviews the criteria, no defensiveness, repairs trust with data._
- [4] How do you handle an under-performing team member?
- [4] Budget is cut by 30%. What do you keep, what do you drop?

## Behavioural
- Tell me about yourself (90 seconds). _Listen for: 90 seconds: role, strengths, one relevant achievement, why this role._
- A bug you found that others missed. _Listen for: STAR with a specific bug, how found, measurable impact; says 'I'._
- A time you pushed back on a release. _Listen for: evidence-based risk case, stakeholder handling, outcome and learning._
- Conflict with a developer or PM.
- A failure and what you changed afterwards.
- How you used AI tools to improve your work.
- Why are you leaving / why this company?

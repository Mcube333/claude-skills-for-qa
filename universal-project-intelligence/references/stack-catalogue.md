# Stack catalogue and how to choose

## Choosing rule (in order)
1. **Match what the repo already uses.** Extend the existing framework, language and runner unless it is clearly broken; consistency beats novelty.
2. **Match the team's language.** UI/API tests in the same language as the product or the QA team's main language make reviews and ownership easier.
3. **Match the platform.** Web, mobile native, hybrid, API-only, desktop.
4. **Match the CI and infra** the team already runs.
5. Introduce a new tool only with a stated reason (capability gap, maintenance cost, speed) and the user's approval.

## Web UI
| Tool | Languages | Strengths | Watch out for |
|---|---|---|---|
| Playwright | TS/JS, Java, Python, .NET | Auto-waiting, multi-browser incl. WebKit, network interception, traces, API testing built in | Java/Python/.NET runners less integrated than TS test runner |
| Selenium WebDriver | Java, Python, C#, JS, Ruby | Mature, huge ecosystem, Grid, real browsers | Needs explicit waits discipline; slower |
| Cypress | JS/TS | Great DX, time travel debugging | Single-tab model, limited multi-origin, JS only |
| WebdriverIO | JS/TS | WebDriver + DevTools, mobile via Appium | Config complexity |

## BDD layer (optional, when business-readable specs are valued)
| Tool | Languages |
|---|---|
| Cucumber | Java, JS/TS, Ruby |
| Reqnroll (SpecFlow successor) | .NET |
| Behave, pytest-bdd | Python |
| Karate | Java (Gherkin-style DSL, strong for API) |
Use BDD when non-engineers read or write scenarios; otherwise plain tests are simpler.

## Mobile
| Tool | Platform | Notes |
|---|---|---|
| Appium (UiAutomator2, XCUITest drivers) | Android, iOS, cross-platform | Any WebDriver language; works with device clouds |
| Espresso | Android | Fast, in-repo with app code (Kotlin/Java) |
| XCUITest | iOS | Swift, in-repo with app code |
| Maestro | Android, iOS | YAML flows, quick to write |
| Detox | React Native | Grey-box, JS |
Device clouds: LambdaTest, BrowserStack, Sauce Labs, AWS Device Farm.

## API and contract
| Tool | Languages |
|---|---|
| REST Assured | Java |
| Playwright API request | TS/JS, Java, Python, .NET |
| pytest + requests/httpx | Python |
| Supertest, Axios + Jest/Vitest | JS/TS |
| Karate | Java/DSL |
| Postman + Newman | Collections, CLI |
| Pact | Consumer-driven contract testing, many languages |
| Schemathesis / Dredd | OpenAPI-driven testing |

## Performance
k6 (JS), JMeter (GUI/XML), Gatling (Scala/Java/Kotlin), Locust (Python), Artillery (JS).

## Runners, assertions, reporting
- Java: TestNG, JUnit 5, AssertJ, Hamcrest; Allure, Extent, Surefire reports.
- JS/TS: Playwright Test, Jest, Vitest, Mocha; Allure, HTML reporters, multiple-cucumber-html-reporter.
- Python: pytest, unittest; Allure, pytest-html.
- .NET: NUnit, xUnit, MSTest; Allure, LivingDoc.

## Other checks to consider
Accessibility (axe-core, Pa11y, Lighthouse), visual regression (Playwright screenshots, Percy, Applitools),
security (OWASP ZAP baseline, dependency scanning), analytics/tracking validation, synthetic monitoring.

## CI/CD
GitHub Actions, Jenkins, GitLab CI, Azure DevOps Pipelines, CircleCI, Bitbucket Pipelines, TeamCity. See `ci-pipelines.md`.

# QA MCP catalogue

> **VERIFY BEFORE USE.** This catalogue is a starting list, not a source of truth. Product names,
> endpoints, maturity, auth and pricing change often and were not all re-checked. Before recommending
> or installing any server, confirm it in the vendor's current docs or the official registry, check
> the publisher and repo ownership, and mark anything you cannot confirm as NOT VERIFIED.
> Where the Source column says "Vendor docs (search ...)", no stable URL is recorded on purpose:
> find the vendor's own documentation or the registry entry yourself rather than trusting a link
> from memory.

Discovery sources: MCP Registry (https://registry.modelcontextprotocol.io/), Docker MCP Catalog
(https://hub.docker.com/mcp). Registry/catalog listing is not a security review.

"Writes" = tools that change state; gate them behind approval.

## Requirements, code, collaboration

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| Atlassian (Jira, Confluence, JSM, Bitbucket) | Vendor docs (search "Atlassian MCP server") | Stories, AC, PRDs, prior defects, traceability, bug drafts | Create/edit issues, comments, pages. OAuth; respects user perms |
| GitHub | https://github.com/github/github-mcp-server | PR diffs, test code, Actions runs, code-scanning alerts | Issues, comments, merges, workflow dispatch. Enable only needed toolsets |
| GitLab | Vendor docs (search "GitLab MCP server") | MRs, pipelines, issues, security findings | Toolsets selectable; version/plan dependent |
| Azure DevOps | https://github.com/microsoft/azure-devops-mcp | Work items, builds, test plans | Prefer hosted remote server |
| Linear | Vendor docs (search "Linear MCP server") | Issues/projects for Linear teams | Read-only scope available |
| Slack | Vendor docs (search "Slack MCP server") | Decisions, defect threads, release context | Posting/DMs; admin approval may be needed |
| Figma | Vendor docs (search "Figma MCP server") | Frames, states, tokens, design parity | Canvas writes are a separate, riskier capability |
| Notion / Google Drive | Vendor docs (search "Notion / Google Drive MCP server"; verify) | PRDs, runbooks, evidence files | Narrow workspace/folder scope |

## Browser, UI, mobile

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| Playwright MCP | Vendor docs (search "Playwright MCP MCP server") | Exploratory web flows, a11y snapshots, screenshots | Node runtime. Does not replace a Java/TestNG suite |
| Chrome DevTools MCP | https://github.com/ChromeDevTools/chrome-devtools-mcp | Console, network, storage, traces, perf insights | Can see/modify session; use QA accounts |
| BrowserStack | Vendor docs (search "BrowserStack MCP server") | Real devices/browsers, run Appium/Selenium/Playwright, a11y, Percy | Licence-dependent features |
| Sauce Labs | Vendor docs (search "Sauce Labs MCP server") | Real-device sessions, jobs, artefacts | Device/shell actions are broad |
| Maestro | Vendor docs (search "Maestro MCP server") | Android/iOS UI flows | Verify device setup and command coverage |
| Deque Axe | Vendor docs (search "Deque Axe MCP server") | Accessibility rules and remediation | Not a substitute for manual AT testing |

Appium: no canonical Appium-owned MCP was established. Treat any Appium MCP wrapper as
community-maintained and review it before use.

## API, payments, events

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| Postman | Vendor docs (search "Postman MCP server") | Collections, environments, specs, mocks, monitors | Use CLI/Newman in CI for repeatable runs |
| Stripe | https://docs.stripe.com/mcp | Payment intents, refunds, subscriptions, webhooks | Sandbox only; refunds/charges are financial writes |
| Razorpay | Vendor docs (search "Razorpay MCP server"; verify) | Payment/order/refund lookups for Razorpay stacks | Test mode only; treat all writes as financial |
| Confluent | Vendor docs (search "Confluent MCP server") | Topics, schemas, consumers, connectors | Managed = read-only; OSS server can mutate |

Contract testing: no first-party Pact MCP assumed. Use Pact/OpenAPI artefacts from source
control and the team's existing runner via CI.

## Data

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| DBHub | https://github.com/bytebase/dbhub | SQL across Postgres/MySQL/SQL Server/Oracle/ClickHouse/SQLite | Enable read-only, row limits, timeouts |
| Metabase | Vendor docs (search "Metabase MCP server"; verify) | Saved questions, ad-hoc SQL against connected DBs, test-data lookup | Can create questions/dashboards; use a read-only DB user |
| Databricks | Vendor docs (search "Databricks MCP server") | Lakehouse/analytics tables, pipeline reconciliation | Scope catalog/schema; SQL perms may allow writes |
| BigQuery | Vendor docs (search "BigQuery MCP server") | Event tables, funnels, ETL output | OAuth scopes can be broad |
| MongoDB | Vendor docs (search "MongoDB MCP server") | Documents, indexes | Read-only role on a test cluster |
| Redis | Vendor docs (search "Redis MCP server") | Cache/session keys, TTLs, streams | Never broad access to prod |

The old `@modelcontextprotocol/server-postgres` reference server is archived; don't copy
old setup snippets for it.

## Observability

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| Sentry | https://mcp.sentry.dev/ | Error groups, stack traces, release correlation | Prefer project-scoped endpoint |
| Grafana | Vendor docs (search "Grafana MCP server") | Prometheus/Loki/Tempo, dashboards, alerts | Can edit dashboards/alerts; scope RBAC |
| Datadog | Vendor docs (search "Datadog MCP server") | Logs, APM, monitors, deploy events | Toolsets change; region-dependent |
| New Relic | Vendor docs (search "New Relic MCP server") | NRQL, entities, alerts | Some tools metered |

## Performance, security, infra

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| Grafana k6 | Vendor docs (search "Grafana k6 MCP server") | Write/validate/run k6 scripts | Generates real load; approved targets only |
| OWASP ZAP | Vendor docs (search "OWASP ZAP MCP server") | DAST, alerts, contexts | Keep on localhost; authorised targets only |
| Burp Suite | Vendor docs (search "Burp Suite MCP server") | Proxy history, controlled requests | Traffic contains secrets; authorised only |
| Semgrep | https://github.com/semgrep/mcp | SAST on changed files | Hosted service experimental |
| Snyk | Vendor docs (search "Snyk MCP server"; verify) | Dependency, code, container and IaC vulnerability scans on the repo or a PR | Needs a Snyk account/token; findings need triage; scans may upload code metadata per plan |
| Trivy | https://github.com/aquasecurity/trivy-mcp | Repo/image vuln & misconfig scan | Findings need triage |
| Docker MCP Toolkit | Vendor docs (search "Docker MCP Toolkit MCP server") | Run/manage containerised MCP servers | Manager, not a test runner |
| AWS / Azure / GCP MCP | Vendor docs (search "AWS / Azure / GCP MCP MCP server"; verify) | Logs, resource state, diagnostics | Disable mutation tools; read-only roles |
| Jenkins MCP plugin | Vendor docs (search "Jenkins MCP plugin MCP server") | Jobs/builds | Review plugin maintenance & auth |

## Analytics, engagement, flags, test management

| Server | Source | QA use | Writes / cautions |
|---|---|---|---|
| MoEngage | Vendor docs (search "MoEngage MCP server"; verify) | User event timelines, user/event attributes, segments, campaigns, behaviour/funnel analysis | Can create/update campaigns, segments, templates and send test messages; read-only by default |
| Google Analytics | Vendor docs (search "Google Analytics MCP server") | GA4 config and reports | Read-only |
| Amplitude | Vendor docs (search "Amplitude MCP server") | Charts, cohorts, taxonomy, experiments | Read/write by permission |
| PostHog | Vendor docs (search "PostHog MCP server") | HogQL, flags, experiments, replay | Read/write; usage charges possible |
| Singular | Vendor docs (search "Singular MCP server"; verify) | Attribution reports, SDK/deep-link config | Reports ≠ payload proof |
| Unleash | Vendor docs (search "Unleash MCP server") | Flag targeting, audit logs, variants | Can change prod behaviour |
| Qase | https://github.com/qase-tms/qase-mcp-server | Cases, suites, runs, results | Plan/region dependent |
| Testmo | Vendor docs (search "Testmo MCP server"; verify) | Cases, runs, results | Choose read-only access |
| Allure TestOps | Vendor docs (search "Allure TestOps MCP server") | Cases, results, shared steps | Has delete/mute tools |
| PractiTest | Vendor docs (search "PractiTest MCP server") | Requirements ↔ tests | Corporate licence |
| TestRail | Vendor docs (search "TestRail MCP server"; verify) | Cases/runs | Do not assume GA |

## Suggested bundles

| Role | Bundle |
|---|---|
| Manual / functional QA | Atlassian + Figma + browser MCP + Postman + Slack |
| Web SDET | Playwright + Chrome DevTools + GitHub/GitLab + Postman + read-only DB + Sentry |
| Mobile QA | BrowserStack or Sauce + Maestro + Atlassian + crash reporting + analytics |
| API/backend QA | Postman + read-only DB + Confluent (if event-driven) + CI + telemetry |
| Analytics QA | Analytics/engagement MCP + warehouse (Databricks/BigQuery/Metabase) + browser/HAR |
| Payments QA | Atlassian + Postman + read-only DB + payment gateway (sandbox) + telemetry |
| QA lead / release | Atlassian + test management + CI + telemetry + Slack + flags |

Start with work tracker + source control/CI + one browser tool + read-only data + one
telemetry tool. Add others only when the product and licences need them.

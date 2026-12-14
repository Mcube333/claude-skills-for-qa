# Claude Skills for QA

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Standard-Agent%20Skills-111111.svg)](https://agentskills.io)
[![Skills Count](https://img.shields.io/badge/Skills-19-2ea44f.svg)](#the-19-skills)

**Nineteen reusable QA & SDET skills** for AI coding agents (**Claude Code, Codex, Cursor, Antigravity, Gemini CLI, GitHub Copilot**). They turn repeatable QA work—onboarding to an unfamiliar codebase, writing Playwright/Appium/REST Assured automation, auditing analytics, debugging flaky tests, and preparing release sign-off—into structured, evidence-first workflows.

> **How skills work:** Each skill is a folder containing a `SKILL.md` (plus optional `references/`, `templates/`, and `scripts/`). Your agent only reads the short skill descriptions at startup and loads the full instructions on demand when your task matches.

---

## Quick Start

1. **Install** all skills (or pick the ones you need):
   ```bash
   npx skills add Mcube333/claude-skills-for-qa
   ```
2. **Describe your QA task** in plain English—the matching skill triggers automatically:
   - *"I just joined this repo. Map the architecture, assess testability, and propose an automation plan."* → **`universal-project-intelligence`**
   - *"Review this PRD for gaps, then write prioritized test cases to Excel."* → **`prd-to-test-cases`**
   - *"This test passes locally but fails 1 in 10 runs in CI. Here is the trace—why?"* → **`flaky-test-debugger`**

---

## The 19 Skills

### 1. Onboarding, Planning & Orchestration
| Skill | What it does | Best for |
|---|---|---|
| [`universal-project-intelligence`](universal-project-intelligence) | Works standalone (with optional sibling handoffs). Phase 1: read-only repo/monorepo discovery pack. Phase 2: build/extend automation (POM, Screenplay, or API-only) + `CLAUDE.md`/`AGENTS.md` + CI. Phase 3: ticket delivery with shared Staging/QA safety and a Python mechanical checker (`scripts/check_mechanical_rules.py`). | Joining a new company/repo or running an end-to-end discover → build → deliver workflow |
| [`prd-to-test-cases`](prd-to-test-cases) | Surfaces PRD/Figma contradictions and gaps first, then writes traceable, prioritized test cases (chat or multi-sheet Excel workbook). | Turning specs, stories, or designs into a reviewed test suite |
| [`regression-scope-planner`](regression-scope-planner) | Maps a PR diff, commit log, or ticket list to impacted flows and scores risk: must-test, should-test, safe-to-skip. | Risk-based regression scoping for releases and hotfixes |
| [`qa-mcp-orchestrator`](qa-mcp-orchestrator) | Coordinates evidence across connected MCP servers (Jira, GitHub, Figma, Playwright, DBs, Sentry, analytics); read-only by default. | Cross-tool story analysis, defect triage, or release readiness |

### 2. Test Automation Writers
| Skill | What it does | Best for |
|---|---|---|
| [`playwright-java-test-writer`](playwright-java-test-writer) | Converts manual test cases into Playwright Java tests with Page Objects, `ThreadLocal` sessions, condition-based waits, TestNG, and Allure. | Automating web flows in Playwright Java |
| [`appium-java-test-writer`](appium-java-test-writer) | Writes cross-platform Android/iOS Appium Java tests or migrates Python/pytest Appium suites to Java. | Mobile automation or Python-to-Java Appium migration |
| [`api-test-writer`](api-test-writer) | Generates REST Assured Java client classes, positive/negative/contract tests, JSON schemas, and a coverage matrix from cURL, Postman, OpenAPI, or HAR. | Building or expanding Java API test automation |

### 3. Specialized Testing & Test Data
| Skill | What it does | Best for |
|---|---|---|
| [`ai-feature-testing`](ai-feature-testing) | Designs property-based tests, rubrics, and metrics for non-deterministic AI features (LLMs, RAG, search/ranking, agents). | Testing chatbots, GenAI outputs, and ML features |
| [`ab-experiment-qa`](ab-experiment-qa) | Builds variant × platform × user-state matrices, checks bucketing/stickiness/SRM, and verifies per-variant analytics. | QA for A/B tests and multivariate experiments |
| [`cross-platform-parity-checker`](cross-platform-parity-checker) | Compares iOS, Android, web, Figma, and PRD side by side and lists every UI/data/behavior mismatch with severity. | Multi-platform UI parity checks |
| [`sql-test-data-finder`](sql-test-data-finder) | Writes safe, read-only SQL (PostgreSQL, MySQL, BigQuery, Snowflake, Redshift, SQL Server) to find test records and integrity issues. | Finding test accounts/states in QA/Staging databases |
| [`synthetic-test-data-generator`](synthetic-test-data-generator) | Generates realistic, fake, seeded test data (IN/US users, products, orders) as CSV, JSON, or SQL `INSERT`s using reserved/fictional values. | Seeding fixtures and boundary/negative test payloads |

### 4. Debugging, Audits & Root-Cause Analysis
| Skill | What it does | Best for |
|---|---|---|
| [`flaky-test-debugger`](flaky-test-debugger) | Classifies flaky test root causes from logs, Playwright `trace.zip`, and TestNG/JUnit/Allure XML, separates test bugs from product bugs, and proposes a real fix. | Tests failing intermittently, in CI only, or in parallel |
| [`analytics-event-auditor`](analytics-event-auditor) | Audits captured events (HAR, CSV/JSON exports) against a tracking spec for missing/duplicate fires, wrong types, enum mismatches, and PII leaks. | Verifying MoEngage, Amplitude, Mixpanel, GA4, or Segment tracking |
| [`api-contract-diff`](api-contract-diff) | Compares two OpenAPI specs, JSON responses, or HARs and classifies changes as breaking, risky, or safe with client impact. | Catching breaking backend changes before release |
| [`production-issue-rca`](production-issue-rca) | Builds a timeline, ranked hypotheses, read-only investigation queries, customer resolution, and regression test for live incidents. | Root-cause analysis on support tickets and staging/prod incidents |

### 5. Reporting, Bug Filing & Career
| Skill | What it does | Best for |
|---|---|---|
| [`bug-report-writer`](bug-report-writer) | Turns rough notes, screenshots, recordings, or test failures into Jira/Linear/Azure DevOps/GitHub bug reports with deduplication. | Filing clean, reproducible defect tickets |
| [`test-execution-reporter`](test-execution-reporter) | Summarizes test sheets, Allure, TestNG/JUnit XML, Playwright, or CI output into stakeholder reports, Slack/Teams updates, and go/no-go calls. | QA sign-off and release readiness summaries |
| [`sdet-interview-coach`](sdet-interview-coach) | Runs level-calibrated mock interviews, quizzes, coding drills, and test-strategy rounds grounded in your resume and JD. | Preparing for QA, SDET, or QA Lead interviews |

---

## Installation

### Option 1: CLI Install (Recommended)
Using the **Skills CLI** (auto-detects installed agents and lets you pick skills):
```bash
npx skills add Mcube333/claude-skills-for-qa
```

Using the **GitHub CLI (`gh`)**:
```bash
gh skill install Mcube333/claude-skills-for-qa                        # pick skills interactively
gh skill install Mcube333/claude-skills-for-qa --all --agent codex   # install all for one agent
```
Supported `--agent` values include `claude-code`, `codex`, `cursor`, `github-copilot`, `gemini-cli`, and `antigravity`.

### Option 2: Manual Install (Project or Global)
Clone the repository and copy the skill folders you want (keep each folder intact):
```bash
git clone https://github.com/Mcube333/claude-skills-for-qa.git
```

| Agent | Project-local folder | Global folder |
|---|---|---|
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` |
| **Google Antigravity** | `.agents/skills/` | `~/.gemini/config/skills/` |
| **OpenAI Codex CLI** | `.codex/skills/` | `~/.codex/skills/` |
| **Cursor** | `.cursor/skills/` | `~/.cursor/skills/` |
| **Gemini CLI** | `.gemini/skills/` | `~/.gemini/skills/` |
| **GitHub Copilot, Amp, Cline, OpenCode** | `.agents/skills/` | — |

Copy all skills into a project at once (Linux/macOS or Git Bash on Windows):
```bash
mkdir -p .agents/skills
for d in claude-skills-for-qa/*/; do [ -f "$d/SKILL.md" ] && cp -R "$d" .agents/skills/; done
```

### Option 3: Claude.ai & ChatGPT
* **Claude.ai / Claude Desktop:** Zip a skill folder (keeping `SKILL.md` inside the folder) and upload it under **Settings → Capabilities → Skills**.
* **ChatGPT / chat-only apps:** Paste the skill's `SKILL.md` into a Project or Custom GPT's instructions and upload its `references/` files as knowledge. Ask for the skill by name.

---

## Python Helpers & Requirements

Several skills include optional **Python 3** helper scripts (standard library only, except `openpyxl` for Excel output in `prd-to-test-cases`):

| Skill | Included Script(s) | Purpose |
|---|---|---|
| `universal-project-intelligence` | `scripts/check_mechanical_rules.py` | Scans diffs/files for secrets, ad-hoc sleeps, skipped tests, and non-synthetic emails |
| `analytics-event-auditor` | `scripts/audit_events.py` | Compares captured events against tracking specs |
| `flaky-test-debugger` | `scripts/flake_stats.py`, `scripts/parse_pw_trace.py` | Computes flakiness rates and parses Playwright traces |
| `prd-to-test-cases` | `scripts/build_workbook.py` | Builds the multi-sheet Excel test suite (`openpyxl`) |
| `synthetic-test-data-generator` | `scripts/*.py` | Deterministic seeded fixture generation |
| `api-contract-diff` | `scripts/*.py` | Deterministic schema/payload diffing |

> In chat-only environments without code execution, the agent follows the written method in `SKILL.md` instead.

---

<details>
<summary><strong>Example Prompts for Every Skill</strong> (click to expand)</summary>

* **`universal-project-intelligence`**: *"I just joined this repo. Map the architecture and business flows, assess testability, and propose a regression plan."*
* **`prd-to-test-cases`**: *"Here is the PRD for our coupon feature. Find contradictions and gaps, then write prioritized test cases as an Excel workbook."*
* **`playwright-java-test-writer`**: *"Automate these 12 manual login and cart test cases in Playwright Java against saucedemo.com."*
* **`appium-java-test-writer`**: *"Convert this pytest Appium login suite to Java with TestNG and Allure, and fix any weak assertions."*
* **`api-test-writer`**: *"Here is a Postman collection for the booking API. Write REST Assured tests with schema validation and a coverage matrix."*
* **`analytics-event-auditor`**: *"Audit this HAR capture against tracking_spec.csv and flag missing events, wrong types, and PII."*
* **`flaky-test-debugger`**: *"This test passes locally but fails in CI about 1 run in 10. Here are the stack trace, trace.zip, and Surefire results. Why?"*
* **`ai-feature-testing`**: *"We are shipping an AI support chatbot. Design test cases and assertions, and tell me how to test it when the answers differ every run."*
* **`bug-report-writer`**: *"Turn these rough notes and the attached screenshot into a Jira bug with steps, expected vs actual, and severity."*
* **`cross-platform-parity-checker`**: *"Compare the order summary screen on iOS, Android, and web against the Figma frame and list every mismatch."*
* **`test-execution-reporter`**: *"Here is the Allure/TestNG report from last night's run. Write a sign-off summary and a go/no-go for the release."*
* **`regression-scope-planner`**: *"Here is the PR diff for the checkout hotfix. What should I regression-test, and what can I safely skip?"*
* **`ab-experiment-qa`**: *"Write a test plan for this A/B experiment on the home banner across Android, iOS, and web, including bucketing and analytics."*
* **`production-issue-rca`**: *"A customer says they paid but the order still shows pending. Here are the ticket and logs. Find the root cause."*
* **`sql-test-data-finder`**: *"Write a read-only query to find a user with an overdue renewal and an active cart in staging."*
* **`synthetic-test-data-generator`**: *"Generate 50 fake users with Indian addresses and phone numbers as CSV, including some invalid edge cases."*
* **`api-contract-diff`**: *"Compare the old and new booking API OpenAPI specs and tell me which changes will break existing clients."*
* **`qa-mcp-orchestrator`**: *"Analyse PROJ-123 and its Figma link, list missing acceptance criteria, and give a risk-based test plan. Read-only."*
* **`sdet-interview-coach`**: *"I have an SDET interview next week. Here is my resume and the JD. Run a mock interview and score my answers."*

</details>

---

## Why I Built These

QA work involves a lot of repeatable engineering discipline: spotting spec contradictions, checking whether tracking events match a plan, diagnosing why a test flakes, and turning manual cases into maintainable automation. Doing it by hand is slow and inconsistent. AI handles the mechanical 80% reliably when given a strict method—and fails when improvised. These skills encode that method so you spend human attention on judgment and product risk.

## License

MIT — see [LICENSE](LICENSE).

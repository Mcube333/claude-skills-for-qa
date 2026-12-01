# Phase 1: Discovery workflow (read-only)

Goal: an accurate, evidence-based picture of how the project is built, run and tested, in a form the user
can read in 15 minutes and come back to later.

## Steps
1. **Root and boundaries.** Find the repository root, workspaces, sub-projects, and whether it is a monorepo.
2. **Repo instructions.** Read `CLAUDE.md`, `AGENTS.md`, `README*`, `CONTRIBUTING*`, `docs/`, ADRs.
3. **Inventory.** Top-level structure, manifests and lockfiles (`package.json`, `pom.xml`, `build.gradle`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `*.csproj`, `Gemfile`, `Cargo.toml`), Dockerfiles, CI files, infra (Terraform, Helm, k8s), schemas and migrations, test folders.
4. **Technology detection.** Languages, frameworks, runtime versions, package managers, entry points, services. Use manifests and imports as evidence, not folder names alone.
5. **Plan.** Size the repo; if large, follow `large-repos.md` and agree a staged plan.
6. **Architecture.** Components and responsibilities, request/data flow, external integrations (payments, auth, analytics, messaging), configuration and feature flags, environments.
7. **APIs and data.** Route definitions, OpenAPI/GraphQL schemas, clients; data stores, key entities, migrations; events and queues.
8. **Business flows.** The 5-10 critical user journeys (sign-up, login, search, checkout, payment, etc.) traced through code where possible.
9. **Build, run, test commands.** How to install, start locally, run each test suite, as documented or as defined in scripts. Mark anything not actually run as UNVERIFIED.
10. **CI/CD and observability.** Pipelines, stages, what runs on PR vs nightly vs release, artifacts, logging/metrics/tracing, error tracking.
11. **QA assessment.** Use `qa-assessment.md`.
12. **Security notes.** Hardcoded secrets (location only), auth model, PII handling, obvious risks - without overstating.
13. **Cross-check** important findings; assign confidence labels.
14. **Write the knowledge pack** using `templates/knowledge-pack.md` in the agreed output folder (default outside the repo, see SKILL.md; new files only).
15. **Summarise** to the user: executive summary, coverage statement (what was analysed/sampled/skipped), top risks, unknowns, Phase 2 recommendation.

## Focused analysis
If the user asks about one area ("how does checkout work?", "what tests cover payments?"), analyse only that
subsystem, state scope and exclusions, and skip the full pack.

## Returning to an analysed project
Use the existing knowledge pack as an index, but re-verify claims against current code before relying on them.
If the pack is stale, propose an update (new dated file, or overwrite only with approval).

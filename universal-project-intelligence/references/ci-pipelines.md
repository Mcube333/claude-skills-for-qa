# CI pipeline requirements (any CI tool)

## Every pipeline must
1. Trigger on pull requests and on pushes to the main branches (plus manual/scheduled runs as needed).
2. Check out code; install the language runtime and dependencies with caching; install browsers/drivers or use an official image that has them.
3. Run the **same command** used locally (e.g. `npm run test:smoke`, `mvn test -Dgroups=smoke`, `pytest -m smoke`).
4. Choose scope by event: smoke on PRs, full regression on main/nightly; allow tag/environment parameters on manual runs.
5. Read environment values and credentials only from the CI secret store; never hardcode them; never echo them.
6. Publish reports (HTML/Allure/JUnit XML) and failure evidence as artifacts, **even when tests fail**.
7. Fail the build clearly when tests fail.
8. Avoid running heavy suites against production or third-party systems the team does not own.

## Tool mapping

| Need | GitHub Actions | Jenkins (declarative) | GitLab CI | Azure DevOps |
|---|---|---|---|---|
| File | `.github/workflows/*.yml` | `Jenkinsfile` | `.gitlab-ci.yml` | `azure-pipelines.yml` |
| Triggers | `on: push / pull_request / workflow_dispatch / schedule` | `triggers {}`, webhooks, `parameters {}` | `rules:` / `workflow:` | `trigger:` / `pr:` / `schedules:` |
| Parameters | `workflow_dispatch.inputs` | `parameters { choice / string }` | `variables` + manual pipelines | `parameters:` |
| Secrets | `secrets.NAME` (repo/environment secrets) | `withCredentials` / `credentials()` | CI/CD variables (masked, protected) | Variable groups / Key Vault |
| Browsers | official Playwright container or install step | Docker agent with browsers | image with browsers | container job or install step |
| Artifacts | `actions/upload-artifact` (with `if: always()`) | `archiveArtifacts`, `publishHTML`, `allure` plugin in `post { always }` | `artifacts: when: always` | `PublishPipelineArtifact`, `PublishTestResults` |
| Matrix | `strategy.matrix` | `matrix {}` / parallel stages | `parallel: matrix:` | `strategy: matrix:` |

## Jenkins stages (typical)
Checkout → Install dependencies → Run tests (parameters: TAG, ENV) → Generate report → Publish report (`post { always }`) → Notify.

## Validation
- GitHub Actions: `actionlint`.
- Jenkins: declarative linter (`jenkins-cli declarative-linter` or the `/pipeline-model-converter/validate` endpoint) if available.
- GitLab: CI Lint in the project UI or API.
If no linter is available, state that the file was reviewed but not machine-validated.

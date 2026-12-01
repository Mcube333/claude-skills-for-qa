# Security analysis (static, evidence-based)

Static review only, unless the user separately approves a security test. Look for:
- authentication, session and token handling; authorization and access-control checks
- input validation, output encoding; injection (SQL/NoSQL/command/template), XSS, CSRF, SSRF, path traversal, unsafe deserialization
- cryptography and TLS configuration; secret management and accidental secret exposure
- sensitive data in logs; PII handling
- dependency and container scanning evidence (is there any? is it enforced in CI?)
- security headers, CORS, rate limiting; file upload/download controls

For each finding record: finding, severity with rationale, affected component, evidence (path:lines), exploitability
assumptions, impact, remediation direction, and what would need validating. Use the finding format in
`templates/knowledge-pack.md`.

Rules:
- Do not claim a vulnerability is exploitable without evidence, and never claim "secure" or "no vulnerabilities" from a limited scan.
- Never reproduce secret values: report the file, key name and approximate location only.
- Treat findings as QA input (what to test), not as a penetration-test result.

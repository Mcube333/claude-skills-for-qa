#!/usr/bin/env python3
"""Mechanical rule checker for universal-project-intelligence.

Checks deterministic rules only (secrets, ad-hoc sleeps, skipped tests, non-synthetic emails).
Judgment calls stay in Markdown instructions.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unittest
from pathlib import Path

SYNTHETIC_DOMAINS = ("example.com", "example.org", "example.net", "test.local")
PLACEHOLDER_HINTS = ("example", "placeholder", "changeme", "dummy", "your_", "<", "${", "process.env", "os.getenv", "system.getenv")

RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("secret-aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "Possible hardcoded AWS access key"),
    ("secret-private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "Private key material in file"),
    ("secret-bearer", re.compile(r"""["']Bearer\s+[A-Za-z0-9\-._~+/]+=*["']"""), "Possible hardcoded Bearer token"),
    (
        "secret-assignment",
        re.compile(r"""(?i)\b(password|passwd|api_?key|secret|token)\s*[:=]\s*["']([^"'\n]{6,})["']"""),
        "Possible hardcoded credential/secret literal",
    ),
    (
        "prohibited-sleep",
        re.compile(r"\b(Thread\.sleep|waitForTimeout|time\.sleep|browser\.pause)\s*\("),
        "Ad-hoc fixed sleep/pause is prohibited by failure-policy.md",
    ),
    (
        "skipped-test",
        re.compile(r"(@Disabled\b|@Ignore\b|@pytest\.mark\.skip\b|\b(?:test|it|describe)\.skip\s*\(|\bx(?:it|describe)\s*\()"),
        "Skipped or disabled test marker found",
    ),
    (
        "non-synthetic-email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"),
        "Non-synthetic email address (use @example.com / .org / .net for test data, never personal data)",
    ),
]


def _is_ignored_file(path: str) -> bool:
    norm = path.replace("\\", "/").lower()
    return norm.endswith(".env.example") or "check_mechanical_rules.py" in norm


def check_lines(path: str, lines: list[tuple[int, str]]) -> list[str]:
    """Scan (line_number, text) pairs for a file and return formatted violation strings."""
    if _is_ignored_file(path):
        return []
    violations: list[str] = []
    for lineno, text in lines:
        for rule_id, pattern, message in RULES:
            match = pattern.search(text)
            if not match:
                continue
            if rule_id == "secret-assignment":
                val = match.group(2).lower()
                if any(hint in val for hint in PLACEHOLDER_HINTS):
                    continue
            if rule_id == "non-synthetic-email":
                domain = match.group(1).lower()
                if domain in SYNTHETIC_DOMAINS:
                    continue
            violations.append(f"{path}:{lineno}: [{rule_id}] {message}")
    return violations


def scan_paths(paths: list[Path]) -> list[str]:
    """Scan files or directories recursively."""
    violations: list[str] = []
    for target in paths:
        files = [target] if target.is_file() else [p for p in target.rglob("*") if p.is_file()]
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            violations.extend(check_lines(str(file_path), list(enumerate(content, start=1))))
    return violations


def scan_git_diff() -> list[str]:
    """Scan added lines in unstaged + staged git diff."""
    violations: list[str] = []
    for diff_args in (["git", "diff", "-U0"], ["git", "diff", "--cached", "-U0"]):
        res = subprocess.run(diff_args, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            continue
        current_file = "<unknown>"
        current_line = 0
        file_lines: list[tuple[int, str]] = []
        for raw in res.stdout.splitlines():
            if raw.startswith("+++ b/"):
                if file_lines:
                    violations.extend(check_lines(current_file, file_lines))
                    file_lines = []
                current_file = raw[6:]
            elif raw.startswith("@@ "):
                m = re.search(r"\+(\d+)", raw)
                current_line = int(m.group(1)) if m else 1
            elif raw.startswith("+") and not raw.startswith("+++"):
                file_lines.append((current_line, raw[1:]))
                current_line += 1
        if file_lines:
            violations.extend(check_lines(current_file, file_lines))
    return violations


class _SelfTests(unittest.TestCase):
    def test_clean_code_passes(self) -> None:
        lines = [
            (1, "const email = 'qa_user@example.com';"),
            (2, "const pass = process.env.QA_PASS;"),
            (3, "await expect(locator).toBeVisible();"),
        ]
        self.assertEqual(check_lines("tests/login.spec.ts", lines), [])

    def test_catches_sleep_skip_secret_and_email(self) -> None:
        lines = [
            (1, "await page.waitForTimeout(3000);"),
            (2, "test.skip('flaky test', async () => {});"),
            (3, "const api_key = 'sk_live_real_secret_value';"),
            (4, "// reported by alice@company.com"),
        ]
        found = check_lines("tests/bad.spec.ts", lines)
        self.assertEqual(len(found), 4)
        self.assertIn("prohibited-sleep", found[0])
        self.assertIn("skipped-test", found[1])
        self.assertIn("secret-assignment", found[2])
        self.assertIn("non-synthetic-email", found[3])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mechanical rule checker for QA automation diffs/files.")
    parser.add_argument("paths", nargs="*", help="Files or directories to scan (defaults to git diff if omitted).")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(_SelfTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    violations = scan_paths([Path(p) for p in args.paths]) if args.paths else scan_git_diff()
    if violations:
        print("\n".join(violations))
        return 1
    print("OK: No mechanical rule violations found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

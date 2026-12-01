#!/usr/bin/env python3
"""Flakiness stats across multiple test runs.

Usage:
  python flake_stats.py run1/ run2/ results/*.xml [--min-runs 2] [--all]

Accepts JUnit/Surefire XML (TEST-*.xml, junitreport) and TestNG (testng-results.xml),
files or directories (searched recursively for *.xml). Each file (or each directory passed
as an argument) is treated as one run unless --per-file is given. Arguments are sorted
naturally (run2 before run10) so run order is deterministic; use --keep-order to keep the
order given on the command line. Files inside a directory are processed in sorted order.

Surefire rerun results: a <testcase> with <flakyFailure>/<flakyError> (passed on a rerun) is
counted as flaky: one pass plus one fail per failed attempt. <rerunFailure>/<rerunError>
without a final <failure> is treated the same way; with a final <failure> the test is
counted as failed (it failed after all reruns).

Prints per test: runs, passes, fails, skips, pass rate, flips (outcome changes between
consecutive runs), and failure messages grouped by a normalized signature (numbers, ids,
hex, uuids, quoted values collapsed) so the same root cause groups together.
"""
import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def iter_xml(path):
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs.sort(key=natural_key)
            for f in sorted(files, key=natural_key):
                if f.endswith(".xml"):
                    yield os.path.join(root, f)
    elif path.endswith(".xml"):
        yield path


NORMALIZERS = [
    (re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I), "<uuid>"),
    (re.compile(r"0x[0-9a-f]+", re.I), "<hex>"),
    (re.compile(r"(Bearer|token[=:])\s*\S+", re.I), r"\1 <redacted>"),
    # quoted values are kept: they often carry the real error text ("Target page ... closed")
    (re.compile(r"\d+(\.\d+)?"), "<n>"),
    (re.compile(r"\s+"), " "),
]


def signature(msg):
    first = (msg or "").strip().splitlines()[0] if msg and msg.strip() else "(no message)"
    s = first[:300]
    for rx, rep in NORMALIZERS:
        s = rx.sub(rep, s)
    return s.strip()[:180]


def parse_junit(root):
    for tc in root.iter("testcase"):
        name = f"{tc.get('classname', '')}.{tc.get('name', '')}".strip(".")
        status, msg = "pass", None
        for tag in ("failure", "error"):
            el = tc.find(tag)
            if el is not None:
                status = "fail"
                msg = el.get("message") or (el.text or "")
                break
        if status == "pass":
            # Surefire/Failsafe rerun elements: failed attempts that were followed by a pass
            attempts = [el for tag in ("flakyFailure", "flakyError", "rerunFailure", "rerunError")
                        for el in tc.findall(tag)]
            if attempts:
                status = "flaky"
                msg = [a.get("message") or (a.text or "") for a in attempts]
        if status == "pass" and tc.find("skipped") is not None:
            status = "skip"
        yield name, status, msg


def parse_testng(root):
    for cls in root.iter("class"):
        cname = cls.get("name", "")
        for m in cls.iter("test-method"):
            if m.get("is-config") == "true":
                continue
            name = f"{cname}.{m.get('name', '')}"
            params = [p.findtext("value", "").strip() for p in m.iter("param")]
            if params:
                name += "[" + ",".join(x[:30] for x in params) + "]"
            st = m.get("status", "").upper()
            status = {"PASS": "pass", "FAIL": "fail", "SKIP": "skip"}.get(st, "skip")
            msg = None
            if status == "fail":
                exc = m.find("exception")
                if exc is not None:
                    msg = (exc.findtext("message") or exc.get("class") or "").strip() or exc.get("class")
            yield name, status, msg


def parse_file(path):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return []
    if root.tag == "testng-results":
        return list(parse_testng(root))
    if root.tag in ("testsuite", "testsuites"):
        return list(parse_junit(root))
    return []


STATUS_RANK = {"fail": 3, "flaky": 2, "pass": 1, "skip": 0}


def build_run(label, files):
    """Merge files into one run dict; warn about duplicate test names (worst status wins)."""
    run, dups = {}, Counter()
    for f in files:
        for name, st, msg in parse_file(f):
            if name in run:
                dups[name] += 1
                if STATUS_RANK[st] < STATUS_RANK[run[name][0]]:
                    continue
            run[name] = (st, msg)
    if dups:
        shown = ", ".join(f"{n} (x{c + 1})" for n, c in list(dups.items())[:5])
        print(f"WARNING: {label}: {len(dups)} duplicate test name(s) within one run, keeping the worst status: {shown}"
              f"{' ...' if len(dups) > 5 else ''}. Data-driven tests without distinct names, or several runs merged "
              f"into one directory? Use --per-file if each file is a separate run.", file=sys.stderr)
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--min-runs", type=int, default=2)
    ap.add_argument("--per-file", action="store_true", help="treat every XML file as its own run")
    ap.add_argument("--all", action="store_true", help="also list stable tests")
    ap.add_argument("--keep-order", action="store_true",
                    help="keep run order as given on the command line (default: natural sort of arguments)")
    args = ap.parse_args()

    paths = args.paths if args.keep_order else sorted(args.paths, key=natural_key)
    runs = []  # list of dict test -> (status, msg)
    for p in paths:
        files = list(iter_xml(p))
        if not files:
            continue
        if os.path.isdir(p) and not args.per_file:
            subdirs = {os.path.dirname(f) for f in files} - {os.path.normpath(p), p}
            if subdirs:
                print(f"WARNING: directory '{p}' has XML files in {len(subdirs)} subdirectories; all {len(files)} "
                      f"file(s) are merged into ONE run. If each subdirectory/file is a separate run, pass them "
                      f"individually or use --per-file.", file=sys.stderr)
            elif len(files) > 1:
                print(f"NOTE: directory '{p}': {len(files)} XML files merged into ONE run (normal for a Surefire "
                      f"reports folder; use --per-file if each file is a separate run).", file=sys.stderr)
            run = build_run(p, files)
            if run:
                runs.append(run)
        else:
            for f in files:
                run = build_run(f, [f])
                if run:
                    runs.append(run)

    if not runs:
        sys.exit("No test results found.")

    history = defaultdict(list)
    for run in runs:
        for name, (st, msg) in run.items():
            if st == "flaky":  # Surefire reruns: each failed attempt, then the passing one
                history[name] += [("fail", m) for m in msg] + [("pass", None)]
            else:
                history[name].append((st, msg))

    rows = []
    for name, res in history.items():
        statuses = [s for s, _ in res if s != "skip"]
        if len(statuses) < args.min_runs:
            continue
        passes, fails = statuses.count("pass"), statuses.count("fail")
        flips = sum(1 for a, b in zip(statuses, statuses[1:]) if a != b)
        sigs = Counter(signature(m) for s, m in res if s == "fail")
        skips = sum(1 for s, _ in res if s == "skip")
        rows.append((name, len(statuses), passes, fails, skips, flips, sigs))

    flaky = [r for r in rows if r[2] > 0 and r[3] > 0]
    always_fail = [r for r in rows if r[2] == 0 and r[3] > 0]
    stable = [r for r in rows if r[3] == 0]

    print(f"# Flake stats: {len(runs)} run(s), {len(rows)} test(s) with >= {args.min_runs} executed runs\n")
    print(f"flaky={len(flaky)}  always-failing={len(always_fail)}  stable={len(stable)}\n")

    def show(title, items):
        if not items:
            return
        print(f"## {title}")
        print("| Test | Runs | Pass | Fail | Pass rate | Flips |")
        print("|---|---|---|---|---|---|")
        for name, n, p, f, _, flips, _s in items:
            print(f"| {name} | {n} | {p} | {f} | {p / n:.0%} | {flips} |")
        print()
        for name, n, p, f, _, flips, sigs in items:
            if sigs:
                print(f"**{name}** failure signatures:")
                for sig, c in sigs.most_common(5):
                    print(f"  - {c}x {sig}")
        print()

    show("Flaky (mixed pass/fail)", sorted(flaky, key=lambda r: (r[2] / r[1], -r[5])))
    show("Always failing (not flaky: real break or env)", always_fail)
    if args.all:
        show("Stable", stable)


if __name__ == "__main__":
    main()

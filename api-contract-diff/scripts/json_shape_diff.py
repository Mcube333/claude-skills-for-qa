#!/usr/bin/env python3
"""Compare the shape of two JSON documents (or two HAR files) and report field-level changes.

Usage:
  python json_shape_diff.py old.json new.json
  python json_shape_diff.py old.har new.har            # compares JSON responses per METHOD + path + status
  python json_shape_diff.py old.json new.json --json   # machine-readable output

Paths use dots and [] for arrays, e.g. data.items[].price. Standard library only.

HAR notes: numeric, UUID and long-hex path segments are normalised to {id}; every JSON response
is kept (merged per METHOD + path + status code); status codes are compared per endpoint.
Both inputs must be the same kind (two HARs or two JSON documents).

Exit codes: 0 = no breaking change found, 1 = at least one breaking change, 2 = bad input/usage.
Classes: breaking, risky, safe, unverifiable (the samples cannot prove or disprove the change,
e.g. the new sample has an empty array so item fields cannot be checked; never counted as breaking).
"""
import argparse
import difflib
import json
import re
import sys
from urllib.parse import urlparse


def type_name(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    return "object"


def shape(node, path="", out=None, empties=None):
    """Map every path to the set of types seen there (arrays merged across items).

    `empties` (a set) collects the paths of arrays that were empty, so callers can tell
    "field removed" from "no items in this sample"."""
    out = {} if out is None else out
    out.setdefault(path or "$", set()).add(type_name(node))
    if isinstance(node, dict):
        for k, v in node.items():
            shape(v, f"{path}.{k}" if path else k, out, empties)
    elif isinstance(node, list):
        if not node and empties is not None:
            empties.add(path or "$")
        for item in node:
            shape(item, f"{path}[]", out, empties)
    return out


def shape_many(bodies):
    out, empties = {}, set()
    for b in bodies:
        shape(b, "", out, empties)
    return out, empties


def _under_empty(path, empties):
    return any(path.startswith(ep + "[]") for ep in empties if ep != "$") or (
        "$" in empties and path.startswith("[]"))


def diff_shapes(old, new, new_empty=()):
    changes = []
    for p in sorted(set(old) - set(new)):
        if _under_empty(p, new_empty):
            changes.append({"path": p, "change": "unverifiable: new sample has an empty array here",
                            "old": sorted(old[p]), "new": None, "class": "unverifiable"})
        else:
            changes.append({"path": p, "change": "removed", "old": sorted(old[p]), "new": None, "class": "breaking"})
    for p in sorted(set(new) - set(old)):
        changes.append({"path": p, "change": "added", "old": None, "new": sorted(new[p]), "class": "safe"})
    for p in sorted(set(old) & set(new)):
        o, n = old[p], new[p]
        if o == n:
            continue
        on, nn = o - {"null"}, n - {"null"}
        if on == nn:
            # only nullability differs
            if "null" in n and "null" not in o:
                cls, what = "risky", "now nullable (clients may not handle null)"
            else:
                cls, what = "safe", "no longer null"
        elif not nn:
            cls, what = "risky", "null in new sample (nullable? real type not observed)"
        elif not on:
            cls, what = "safe", "was null in old sample; value type now observed"
        else:
            cls, what = "breaking", "type changed"
        changes.append({"path": p, "change": what, "old": sorted(o), "new": sorted(n), "class": cls})
    # possible renames: removed + added leaf with same types and similar last segment
    def tokens(path):
        leaf = path.split(".")[-1].replace("[]", "")
        return set(t.lower() for t in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", leaf.replace("_", " ")))

    removed = [c for c in changes if c["change"] == "removed"]
    added = [c for c in changes if c["change"] == "added"]
    renames = []
    for r in removed:
        leaf = r["path"].split(".")[-1].replace("[]", "").replace("_", "").lower()
        best, score = None, 0.0
        for a in added:
            if a["new"] != r["old"]:
                continue
            cand = a["path"].split(".")[-1].replace("[]", "").replace("_", "").lower()
            t_old, t_new = tokens(r["path"]), tokens(a["path"])
            jaccard = len(t_old & t_new) / len(t_old | t_new) if (t_old | t_new) else 0.0
            s = max(difflib.SequenceMatcher(None, leaf, cand).ratio(), jaccard)
            if s > score:
                best, score = a, s
        if best and score >= 0.6:
            renames.append({"old": r["path"], "new": best["path"], "similarity": round(score, 2)})
    order = {"breaking": 0, "risky": 1, "unverifiable": 2, "safe": 3}
    changes.sort(key=lambda c: (order[c["class"]], c["path"]))
    return changes, renames


ID_SEGMENT = re.compile(r"^(\d+|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}|[0-9a-fA-F]{16,})$")


def normalise_path(path):
    return "/".join("{id}" if ID_SEGMENT.match(seg) else seg for seg in path.split("/"))


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"error: cannot read {path} as JSON: {e}")
    if isinstance(data, dict) and "log" in data and "entries" in data.get("log", {}):
        # endpoint key -> {status -> [json bodies]}; statuses are recorded even for non-JSON responses
        endpoints = {}
        for e in data["log"]["entries"]:
            req, resp = e.get("request", {}), e.get("response", {})
            key = f"{req.get('method', 'GET')} {normalise_path(urlparse(req.get('url', '')).path)}"
            status = resp.get("status")
            slot = endpoints.setdefault(key, {}).setdefault(status, [])
            content = resp.get("content", {})
            text = content.get("text")
            if not text or "json" not in content.get("mimeType", ""):
                continue
            try:
                slot.append(json.loads(text))
            except (ValueError, TypeError):
                continue
        return endpoints, True
    return data, False


def report(name, changes, renames):
    lines = [f"## {name}"]
    if not changes:
        return "\n".join(lines + ["No shape changes.", ""])
    verdict = "Breaking" if any(c["class"] == "breaking" for c in changes) else (
        "Risky" if any(c["class"] == "risky" for c in changes) else "Safe")
    unver = sum(1 for c in changes if c["class"] == "unverifiable")
    if unver:
        verdict += f" ({unver} unverifiable: sample cannot confirm; get a sample with data)"
    lines.append(f"Verdict: {verdict}")
    lines.append("| Path | Change | Old | New | Class |")
    lines.append("|---|---|---|---|---|")
    for c in changes:
        fmt = lambda t: "-" if t is None else "/".join(t)
        lines.append(f"| {c['path']} | {c['change']} | {fmt(c['old'])} | {fmt(c['new'])} | {c['class']} |")
    if renames:
        lines.append("Possible renames (breaking for old clients):")
        lines += [f"- {r['old']} -> {r['new']} (similarity {r['similarity']})" for r in renames]
    lines.append("")
    return "\n".join(lines)


def compare_har(old, new):
    results = {}
    for key in sorted(set(old) | set(new)):
        if key not in new:
            results[key] = ([{"path": "$", "change": "endpoint removed", "old": ["present"], "new": None, "class": "breaking"}], [])
            continue
        if key not in old:
            results[key] = ([{"path": "$", "change": "endpoint added", "old": None, "new": ["present"], "class": "safe"}], [])
            continue
        o_st, n_st = old[key], new[key]
        o_codes, n_codes = set(o_st), set(n_st)
        status_changes = []
        if o_codes != n_codes:
            if len(o_codes) == 1 and len(n_codes) == 1:
                status_changes.append({"path": "$status", "change": "status code changed",
                                       "old": [str(*o_codes)], "new": [str(*n_codes)], "class": "breaking"})
            else:
                for c in sorted(o_codes - n_codes, key=str):
                    status_changes.append({"path": "$status", "change": "status not observed in new capture (not exercised?)",
                                           "old": [str(c)], "new": None, "class": "risky"})
                for c in sorted(n_codes - o_codes, key=str):
                    status_changes.append({"path": "$status", "change": "new status code observed",
                                           "old": None, "new": [str(c)], "class": "risky"})
        if status_changes:
            results[f"{key} (status codes)"] = (status_changes, [])
        common = sorted(o_codes & n_codes, key=str)
        pairs = [(c, c) for c in common]
        if not common and len(o_codes) == 1 and len(n_codes) == 1:
            pairs = [(next(iter(o_codes)), next(iter(n_codes)))]  # status changed: still compare the bodies
        multi = len(o_codes | n_codes) > 1
        for oc, nc in pairs:
            ob, nb = o_st[oc], n_st[nc]
            if not ob and not nb:
                continue
            label = f"{key} [{oc}]" if multi or oc != nc else key
            if not ob or not nb:
                results[label] = ([{"path": "$", "change": "JSON body only in " + ("new" if nb else "old") + " capture",
                                    "old": None, "new": None, "class": "unverifiable"}], [])
                continue
            (os_, _), (ns_, nempty) = shape_many(ob), shape_many(nb)
            results[label] = diff_shapes(os_, ns_, nempty)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    old, old_har = load(a.old)
    new, new_har = load(a.new)
    if old_har != new_har:
        print("error: mixed inputs: one file is a HAR capture and the other is plain JSON. "
              "Compare two HARs, or two JSON documents (extract the response body from the HAR first).", file=sys.stderr)
        sys.exit(2)
    if old_har:
        results = compare_har(old, new)
    else:
        (os_, _), (ns_, nempty) = shape_many([old]), shape_many([new])
        results = {"response": diff_shapes(os_, ns_, nempty)}
    if a.json:
        print(json.dumps({k: {"changes": c, "renames": r} for k, (c, r) in results.items()}, indent=2))
    else:
        print("\n".join(report(k, c, r) for k, (c, r) in results.items()))
    sys.exit(1 if any(c["class"] == "breaking" for cs, _ in results.values() for c in cs) else 0)


if __name__ == "__main__":
    main()

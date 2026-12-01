#!/usr/bin/env python3
"""Generate reproducible, obviously fake test data (standard library only).

Examples:
  python generate.py --entity users --count 50 --locale IN --seed 42 --format csv
  python generate.py --entity orders --count 20 --seed 7 --format json
  python generate.py --entity users --count 20 --with-edge-cases
  python generate.py --entity orders --count 20 --users-count 50 --format sql

Default --seed is 42, so repeated runs without --seed give identical output.
"""
import argparse
import csv
import io
import json
import random
import sys
from datetime import datetime, timedelta

FIRST = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Sara", "Arjun", "Zoya", "Ishaan", "Anaya",
         "Liam", "Emma", "Noah", "Olivia", "Lucas", "Mia"]
LAST = ["Sharma", "Khan", "Iyer", "Patel", "Reddy", "Das", "Nair", "Singh", "Smith", "Garcia", "Brown", "Lee"]
CITIES = {"IN": [("Bengaluru", "KA", "560"), ("Mumbai", "MH", "400"), ("Delhi", "DL", "110"), ("Pune", "MH", "411"),
                 ("Hyderabad", "TS", "500"), ("Chennai", "TN", "600")],
          "US": [("Austin", "TX", "787"), ("Denver", "CO", "802"), ("Seattle", "WA", "981"), ("Boston", "MA", "021")]}
# Fictional ranges: IN all-zero subscriber numbers; US NANP 555-01XX (reserved for fiction) with a varying area code.
PHONE_CAPACITY = {"IN": 100000, "US": 79900}
CURRENCY = {"IN": "INR", "US": "USD"}
PRODUCTS = ["Oak Bed", "Fabric Sofa", "Study Table", "Office Chair", "Wardrobe", "Bookshelf", "Dining Set", "TV Unit"]
STATUSES = ["created", "paid", "shipped", "delivered", "cancelled"]

EDGE_NAMES = ["A", "Anne-Marie O'Neil", "José Núñez", "मोहम्मद", "X" * 50]
# each pattern receives the row index so every edge email stays unique
EDGE_EMAIL_PATTERNS = [lambda j: f"a+filter{j}@example.com",
                       lambda j: f"first.last{j}@sub.example.org",
                       lambda j: ("x" * (64 - len(str(j)))) + str(j) + "@example.com"]
NEGATIVE = [("", "not-an-email", "abc"), ("   ", "two@@example.com", "123"),
            ("<script>alert(1)</script>", "trailing.@example.com", "+91 12")]


def make_phone(locale, n):
    if locale == "IN":
        return f"+91 00000 {n % 100000:05d}"
    return f"+1 {201 + n // 100}-555-01{n % 100:02d}"


def make_user(rng, i, locale, phone_n):
    first, last = rng.choice(FIRST), rng.choice(LAST)
    city, state, pin = rng.choice(CITIES[locale])
    return {
        "id": f"TEST-U{i:05d}",
        "case_type": "valid",
        "name": f"{first} {last}",
        "email": f"{first.lower()}.{last.lower()}.{i}@example.com",
        "phone": make_phone(locale, phone_n),
        "city": city,
        "state": state,
        "postcode": f"{pin}{rng.randint(0, 999):03d}" if locale == "IN" else f"{pin}{rng.randint(0, 99):02d}",
        "created_at": (datetime(2026, 1, 1) + timedelta(minutes=rng.randint(0, 400000))).isoformat(timespec="seconds"),
    }


def users(rng, count, locale, edge):
    rows = [make_user(rng, i, locale, i) for i in range(1, count + 1)]
    if edge:
        for j, name in enumerate(EDGE_NAMES):
            r = make_user(rng, 90000 + j, locale, count + 1 + j)  # unique phone beyond the valid block
            r.update(id=f"TEST-UE{j:03d}", case_type="boundary", name=name,
                     email=EDGE_EMAIL_PATTERNS[j % len(EDGE_EMAIL_PATTERNS)](j))
            rows.append(r)
        for j, (name, email, phone) in enumerate(NEGATIVE):
            r = make_user(rng, 91000 + j, locale, 0)
            r.update(id=f"TEST-UN{j:03d}", case_type="negative", name=name, email=email, phone=phone)
            rows.append(r)
    return rows


def products(rng, count, locale):
    return [{"id": f"TEST-P{i:04d}", "case_type": "valid", "name": f"{rng.choice(PRODUCTS)} {i}",
             "price": round(rng.randint(5, 300) * 100.0, 2), "currency": CURRENCY[locale],
             "stock": rng.choice([0, 0, 1, 5, 20, 100])} for i in range(1, count + 1)]


def orders(rng, count, locale, users_count=None):
    """user_id refers to TEST-U00001..TEST-U<users_count>; default is about one user per 3 orders."""
    users_count = users_count or max(1, count // 3)
    catalogue = products(rng, 20, locale)
    out = []
    for i in range(1, count + 1):
        lines = []
        for k in range(rng.randint(1, 4)):
            p = rng.choice(catalogue)
            qty = rng.randint(1, 3)
            lines.append({"line": k + 1, "product_id": p["id"], "unit_price": p["price"], "quantity": qty,
                          "amount": round(p["price"] * qty, 2)})
        created = datetime(2026, 1, 1) + timedelta(minutes=rng.randint(0, 400000))
        status = rng.choice(STATUSES)
        # lifecycle timestamps exist only once the status reached that stage: created < paid < shipped < delivered
        t = created
        stamps = {"paid_at": None, "shipped_at": None, "delivered_at": None}
        if status == "cancelled":
            t = created + timedelta(hours=rng.randint(1, 48))
        else:
            for stage, field in (("paid", "paid_at"), ("shipped", "shipped_at"), ("delivered", "delivered_at")):
                if STATUSES.index(status) >= STATUSES.index(stage):
                    t = t + timedelta(hours=rng.randint(1, 48))
                    stamps[field] = t.isoformat(timespec="seconds")
        out.append({
            "id": f"TEST-O{i:05d}", "case_type": "valid", "user_id": f"TEST-U{rng.randint(1, users_count):05d}",
            "status": status, "currency": CURRENCY[locale],
            "total": round(sum(l["amount"] for l in lines), 2),  # always equals the sum of lines
            "created_at": created.isoformat(timespec="seconds"),
            **stamps,
            "updated_at": (t if t > created else created + timedelta(hours=1)).isoformat(timespec="seconds"),
            "lines": lines,
        })
    return out


def to_csv(rows):
    if not rows:
        return ""
    flat = [{k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()} for r in rows]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(flat[0].keys()))
    w.writeheader()
    w.writerows(flat)
    return buf.getvalue()


def sql_val(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def to_sql(entity, rows):
    """INSERT statements (test environments only). Orders also emit order_lines rows."""
    def ins(table, recs):
        out = []
        for r in recs:
            cols = [k for k in r if k != "lines"]
            out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(sql_val(r[c]) for c in cols)});")
        return out
    stmts = ins(entity, rows)
    if entity == "orders":
        for r in rows:
            stmts += ins("order_lines", [{"order_id": r["id"], **ln} for ln in r["lines"]])
    return "\n".join(stmts) + ("\n" if stmts else "")


def main():
    try:  # avoid UnicodeEncodeError on Windows cp1252 consoles (edge-case names are non-ASCII)
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError, OSError):
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--entity", choices=["users", "orders", "products"], required=True)
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--locale", choices=list(CITIES), default="IN")
    ap.add_argument("--seed", type=int, default=42, help="default 42 (output is identical across runs)")
    ap.add_argument("--format", choices=["csv", "json", "sql"], default="csv")
    ap.add_argument("--users-count", type=int, help="orders only: user_id is drawn from TEST-U00001..N "
                                                     "(default: count//3, min 1); use the --count you used for users")
    ap.add_argument("--with-edge-cases", action="store_true", help="users only: add boundary and negative records")
    a = ap.parse_args()
    if a.count < 0:
        ap.error("--count must be >= 0")
    if a.users_count is not None and a.users_count < 1:
        ap.error("--users-count must be >= 1")
    if a.entity == "users" and a.count + 8 > PHONE_CAPACITY[a.locale]:
        ap.error(f"--count too large for unique {a.locale} fictional phone numbers "
                 f"(max {PHONE_CAPACITY[a.locale] - 8})")
    rng = random.Random(a.seed)
    if a.entity == "users":
        rows = users(rng, a.count, a.locale, a.with_edge_cases)
    elif a.entity == "orders":
        rows = orders(rng, a.count, a.locale, a.users_count)
    else:
        rows = products(rng, a.count, a.locale)
    if a.format == "json":
        out = json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
    elif a.format == "sql":
        out = to_sql(a.entity, rows)
    else:
        out = to_csv(rows)
    sys.stdout.write(out)


if __name__ == "__main__":
    main()

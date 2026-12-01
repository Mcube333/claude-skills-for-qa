---
name: synthetic-test-data-generator
description: Generate realistic but completely fake test data - users (with phone, email, address), products and orders with line items - for India (IN) or US locales, as CSV, JSON or SQL INSERT statements (test environments only). Includes optional boundary and negative user records, keeps records consistent (order totals match lines, lifecycle dates match status, unique fields stay unique), uses reserved/fictional values so nothing can reach a real person (example.com emails, all-zero IN phone numbers, 555-01XX US numbers), and is reproducible with a seed (default 42). For other entities, countries or output formats it guides writing the data by hand under the same safety rules. Use this whenever the user needs test data, fixtures, seed data, sample payloads, a CSV of users, data for a data-driven test, or boundary/negative inputs for a form or API - even if they don't say "synthetic".
---

# Synthetic Test Data Generator

Test data needs to look real enough to exercise the code, but must never be real: no actual people,
deliverable emails, live phone numbers or working cards. It also has to be internally consistent, or
tests fail for the wrong reason.

## Workflow

1. **Clarify the shape:** entities and fields (or a sample record/schema the user shares), count,
   country/locale (affects phone, postcode, currency, names, address format), output format, and
   whether related entities are needed (users -> orders -> payments).
2. **Choose the mix:** the script generates valid records only; `--with-edge-cases` (users) appends a fixed set of
   5 boundary and 3 negative records on top, labelled in a `case_type` column. For any other ratio (e.g. a
   70/20/10 valid/boundary/negative split) or other entities, write the extra rows by hand. See
   `references/value-catalogue.md` for boundary and negative values per field type.
3. **Keep it safe:** emails on `example.com` / `example.org`; phone numbers from reserved or obviously
   fake ranges (script: IN all-zero `+91 00000 xxxxx`, US `+1 2xx-555-01xx`); if you hand-write payment
   cards, use only the gateway's published test numbers (the script does not generate cards); IDs prefixed (e.g. `TEST-`); never real addresses of real buildings when avoidable.
4. **Keep it consistent:** totals equal the sum of lines, created < paid < shipped < delivered dates (a timestamp exists only once the status reached that stage), statuses
   valid for their dates, foreign keys point to generated parents, unique fields unique.
5. **Make it reproducible:** use `scripts/generate.py` with a fixed `--seed` for larger sets so the same
   data can be regenerated in CI. For small sets (< 30 rows) write the data directly.

## Using the script

`scripts/generate.py` uses only the Python standard library:

```
python scripts/generate.py --entity users --count 50 --locale IN --seed 42 --format csv > users.csv
python scripts/generate.py --entity orders --count 100 --seed 7 --format json > orders.json
python scripts/generate.py --entity users --count 20 --with-edge-cases --format csv
python scripts/generate.py --entity orders --count 100 --users-count 50 --format sql > seed.sql
```

- Entities: `users`, `orders` (with line items and consistent totals), `products`. Locales: `IN` (default), `US`.
  Formats: `csv`, `json`, `sql` (INSERT statements; orders also emit `order_lines`). For other entities, countries
  or formats, extend the script or write the data directly following the same safety rules.
- `--seed` defaults to 42, so runs without it are identical; change it for a different set.
- `--count 0` yields an empty result (`[]` / empty CSV / no SQL).
- Orders reference users `TEST-U00001..TEST-U<N>`: pass `--users-count N` equal to the `--count` you used for the
  users file so every `user_id` exists (default: orders/3).
- Edge-case users keep emails and phones unique; the negative rows deliberately contain invalid values.
- SQL is for test databases only and assumes table/column names equal the field names; adjust to your schema.

## Output

The data in the requested format, then 2-3 lines: how many records of each case type, the seed used,
and any field you had to assume.

# Dialect notes

| Need | PostgreSQL | Redshift | MySQL | SQL Server | BigQuery | Snowflake |
|---|---|---|---|---|---|---|
| Limit rows | `LIMIT 20` at the end | `LIMIT 20` at the end | `LIMIT 20` at the end | `TOP 20` clause right after `SELECT` (or `OFFSET 0 ROWS FETCH NEXT 20 ROWS ONLY` after `ORDER BY`) | `LIMIT 20` at the end | `LIMIT 20` at the end (or `TOP 20` after `SELECT`) |
| Today | `CURRENT_DATE` | `CURRENT_DATE` | `CURDATE()` | `CAST(GETDATE() AS date)` | `CURRENT_DATE()` | `CURRENT_DATE` |
| Days ago | `CURRENT_DATE - INTERVAL '3 days'` | `DATEADD(day,-3,CURRENT_DATE)` | `CURDATE() - INTERVAL 3 DAY` | `DATEADD(day,-3,GETDATE())` | `DATE_SUB(CURRENT_DATE(), INTERVAL 3 DAY)` | `DATEADD(day,-3,CURRENT_DATE)` |
| Case-insensitive match | `ILIKE '%x%'` | `ILIKE '%x%'` | `LIKE` (default collation is usually case-insensitive) | `LIKE` (depends on collation) | `LOWER(col) LIKE '%x%'` | `ILIKE '%x%'` |
| JSON field | `col->>'key'` | `JSON_EXTRACT_PATH_TEXT(col,'key')` | `col->>'$.key'` | `JSON_VALUE(col,'$.key')` | `JSON_VALUE(col,'$.key')` | `col:key::string` |
| Random sample | `ORDER BY RANDOM() LIMIT 20` | `ORDER BY RANDOM() LIMIT 20` | `ORDER BY RAND() LIMIT 20` | `SELECT TOP 20 ... ORDER BY NEWID()` | `ORDER BY RAND() LIMIT 20` | `FROM <table> SAMPLE (20 ROWS)` (clause after the table, not a suffix of the query) |

Syntax placement matters: `TOP` (SQL Server) belongs right after `SELECT`; `SAMPLE` (Snowflake) belongs
after the table in `FROM`; `LIMIT` goes at the very end.

Redshift note: it descends from an old PostgreSQL fork, so do not assume current PostgreSQL features
(no `->>` JSON operators, fewer array/JSON functions, some functions run on the leader node only). Primary
key, unique and foreign key constraints are informational and not enforced, so duplicates and orphans can
exist; that makes the integrity checks more useful, not less. Prefer simple constructs and test the query.

## Safe execution

- **Where to run:** use a read replica, a warehouse or a test environment, not the primary production
  OLTP database. A heavy scan on the primary can slow real customers. If only production is available,
  keep queries narrow (indexed key, short date range, `LIMIT`) and ask the owning team first.
- **Timeouts and cost caps:** PostgreSQL/Redshift `SET statement_timeout = '30s'`; MySQL
  `SELECT /*+ MAX_EXECUTION_TIME(30000) */ ...`; SQL Server `SET LOCK_TIMEOUT 5000` (and a client query
  timeout); BigQuery dry run first and set a maximum bytes billed; Snowflake `STATEMENT_TIMEOUT_IN_SECONDS`
  and a small warehouse. Add `WITH (NOLOCK)`-style hints only if the DBA team agrees.
- **Masking examples** (when a contact field is unavoidable): phone `'******' || RIGHT(phone, 4)`
  (PostgreSQL/Redshift/Snowflake), `CONCAT('******', RIGHT(phone, 4))` (MySQL/SQL Server/BigQuery);
  email: keep the first two characters and the domain, e.g. `LEFT(email, 2) || '***' || SUBSTRING(email FROM POSITION('@' IN email))`
  in PostgreSQL (adapt per dialect). Prefer selecting only IDs.

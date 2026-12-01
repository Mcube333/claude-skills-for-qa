# Change classification rules

| Change | Response (server -> client) | Request (client -> server) |
|---|---|---|
| Field removed | Breaking | Safe if server ignores it; breaking if server now rejects unknown fields |
| Field added | Safe (optional) | Breaking if required; safe if optional |
| Field renamed | Breaking | Breaking |
| Type changed (number <-> string, object <-> array) | Breaking | Breaking |
| Optional -> required | Safe for clients | Breaking |
| Required -> optional / nullable | Risky (clients may crash on null) | Safe |
| Enum value added | Risky (old clients may not handle) | Safe |
| Enum value removed | Safe for clients reading (note it; check clients don't send it back) | Breaking |
| Array empty in the new sample (items seen before) | Unverifiable: not a removal; get a sample with data | n/a |
| null <-> value (sample shows null where a value was, or the reverse) | Risky when a value becomes null; safe when null becomes a value | n/a |
| Format changed (date, decimals, currency string) | Risky | Risky |
| Status code changed | Breaking | n/a |
| Endpoint removed / path changed | Breaking | Breaking |
| Auth / header requirement added | Breaking | Breaking |
| Pagination / default sort changed | Risky | Risky |

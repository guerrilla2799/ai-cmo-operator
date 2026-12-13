# Claims register

Last reviewed: never

Numbers, customer names, people, and quotes the AI CMO may use. Each row has a source and a clearance. `extract_claims.py` reads the table at the bottom of this file, one claim per row.

- Type: `number`, `customer`, `person`, `partner`, or `quote`.
- Value: what appears in copy. For a number, the figure with its unit (`140 customers`, `$2.4M`, `38%`). For a customer, the name. For a quote, the exact words without quotation marks.
- Cleared: `external` (any audience), `internal` (inside the company only), or `no` (don't use yet).
- Source: where a reader could check it. A report, a file under `workspace/inputs/`, a recording with a timestamp, or a signed approval.

Example rows, shown in a code block so the script ignores them:

```text
| R-001 | number | Customers live | 140 customers | CRM export 2026-11-30.csv | external | 2026-11-30 |
| R-002 | customer | Logo approved for the website | Example Freight Co | signed logo release, 2026-10-02 | external | 2026-10-02 |
| R-003 | quote | Ops lead on onboarding | We were live in nine days and nobody had to babysit it. | call recording 2026-11-14, 12:40 | internal | 2026-11-14 |
```

| ID | Type | Claim | Value | Source | Cleared | As of |
|---|---|---|---|---|---|---|

# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**INVALID OR INCOMPLETE — see the issues below.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 4.6 | 8.8 | 122.8 | 136.3 | 0.04× | 8192.0 · 2981.9 · 149.5 · 119.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 0.3 | 0.7 | 8.8 | 10.0 |
| c02_store_pivot | 0.3 | 0.6 | 8.5 | 9.8 |
| c03_margin_top | 0.2 | 0.6 | 9.2 | 9.4 |
| c04_having_band | 0.3 | 0.6 | 8.6 | 9.9 |
| c05_nested_in | 0.3 | 0.7 | 8.6 | 9.3 |
| c06_churn_not_in | 0.4 | 0.5 | 8.9 | 9.4 |
| c07_before_after | 0.3 | 0.6 | 8.8 | 9.3 |
| c08_scalar_share | 0.4 | 0.6 | 8.4 | 9.6 |
| c09_union_all | 0.3 | 0.5 | 8.3 | 9.7 |
| c10_day_region_grid | 0.4 | 0.6 | 8.5 | 9.8 |
| c11_star_month | 0.2 | 0.6 | 8.1 | 9.2 |
| c12_distinct | 0.3 | 0.6 | 8.5 | 9.7 |
| c13_id_range | 0.2 | 0.7 | 8.3 | 9.9 |
| c14_customer_history | 0.3 | 0.6 | 8.7 | 9.5 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- RAMSQL: cache-proof correctness checks failed (see ramsql/checks.txt)


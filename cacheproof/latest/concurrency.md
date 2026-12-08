# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,237.2 | 35.1 | 314.7 | 289.6 | **3.93×** | 40.4 · 3047.4 · 219.1 · 157.7 |
| 48 | 1,228.8 | 42.5 | 324.1 | 329.1 | **3.79×** | 72.7 · 3113.0 · 315.4 · 260.1 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 87.6 | 3.1 | 22.0 | 22.5 |
| c02_store_pivot | 87.8 | 2.9 | 24.1 | 23.3 |
| c03_margin_top | 88.7 | 3.1 | 23.4 | 24.0 |
| c04_having_band | 87.5 | 3.1 | 23.8 | 23.9 |
| c05_nested_in | 89.3 | 3.0 | 22.9 | 22.7 |
| c06_churn_not_in | 88.1 | 3.1 | 23.2 | 22.6 |
| c07_before_after | 88.4 | 3.3 | 23.5 | 22.9 |
| c08_scalar_share | 88.0 | 3.1 | 23.2 | 23.1 |
| c09_union_all | 87.2 | 3.3 | 23.6 | 23.1 |
| c10_day_region_grid | 89.4 | 3.2 | 23.3 | 22.5 |
| c11_star_month | 88.3 | 3.0 | 23.4 | 23.2 |
| c12_distinct | 87.4 | 3.2 | 23.2 | 23.1 |
| c13_id_range | 87.8 | 3.3 | 23.7 | 23.7 |
| c14_customer_history | 88.6 | 3.0 | 23.9 | 23.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 2, 24 clients: 1 errors
- IRDB trial 2, 24 clients: 1 wrong


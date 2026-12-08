# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 816.2 | 25.3 | 243.2 | 250.4 | **3.36×** | 76.8 · 2719.7 · 315.4 · 186.4 |
| 48 | 811.0 | 26.5 | 243.4 | 255.9 | **3.33×** | 121.9 · 4784.1 · 438.3 · 348.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 58.9 | 1.9 | 17.4 | 18.1 |
| c02_store_pivot | 58.1 | 1.9 | 17.3 | 17.9 |
| c03_margin_top | 58.9 | 1.9 | 18.2 | 18.5 |
| c04_having_band | 59.0 | 1.9 | 17.5 | 18.0 |
| c05_nested_in | 58.1 | 1.9 | 17.9 | 18.2 |
| c06_churn_not_in | 57.5 | 1.9 | 17.4 | 17.3 |
| c07_before_after | 58.8 | 1.9 | 17.8 | 18.7 |
| c08_scalar_share | 58.8 | 1.9 | 17.9 | 18.1 |
| c09_union_all | 59.1 | 2.0 | 17.1 | 18.0 |
| c10_day_region_grid | 56.6 | 1.8 | 18.1 | 18.0 |
| c11_star_month | 57.4 | 1.9 | 17.7 | 18.8 |
| c12_distinct | 58.4 | 1.8 | 17.4 | 17.8 |
| c13_id_range | 57.2 | 1.9 | 18.3 | 18.9 |
| c14_customer_history | 59.2 | 1.8 | 17.9 | 18.1 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 2, 48 clients: 1 wrong


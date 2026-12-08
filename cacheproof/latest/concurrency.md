# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 965.0 | 28.8 | 255.3 | 254.2 | **3.78×** | 65.0 · 2261.0 · 256.0 · 182.3 |
| 48 | 964.6 | 33.1 | 262.9 | 259.4 | **3.67×** | 103.4 · 3899.4 · 356.4 · 323.6 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 70.4 | 2.2 | 18.5 | 18.6 |
| c02_store_pivot | 68.2 | 2.4 | 19.5 | 18.3 |
| c03_margin_top | 68.2 | 2.4 | 18.4 | 18.3 |
| c04_having_band | 68.2 | 2.5 | 18.3 | 18.7 |
| c05_nested_in | 69.1 | 2.5 | 18.8 | 18.6 |
| c06_churn_not_in | 68.6 | 2.5 | 18.7 | 18.7 |
| c07_before_after | 69.3 | 2.2 | 18.4 | 18.9 |
| c08_scalar_share | 70.2 | 2.4 | 19.0 | 18.2 |
| c09_union_all | 69.4 | 2.2 | 19.7 | 17.8 |
| c10_day_region_grid | 68.3 | 2.5 | 18.9 | 18.7 |
| c11_star_month | 68.7 | 2.3 | 18.6 | 18.7 |
| c12_distinct | 68.2 | 2.5 | 19.0 | 18.6 |
| c13_id_range | 69.3 | 2.2 | 18.5 | 18.7 |
| c14_customer_history | 69.4 | 2.3 | 18.7 | 18.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 1, 48 clients: 1 errors


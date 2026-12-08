# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,272.5 | 34.8 | 315.6 | 305.1 | **4.03×** | 43.5 · 2719.7 · 239.6 · 145.4 |
| 48 | 1,291.9 | 43.8 | 326.0 | 316.7 | **3.96×** | 66.6 · 2981.9 · 323.6 · 260.1 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 91.5 | 3.2 | 23.5 | 22.0 |
| c02_store_pivot | 92.0 | 3.0 | 23.1 | 22.4 |
| c03_margin_top | 90.7 | 3.3 | 23.1 | 22.7 |
| c04_having_band | 92.0 | 3.0 | 23.1 | 23.0 |
| c05_nested_in | 91.3 | 3.0 | 23.5 | 23.3 |
| c06_churn_not_in | 91.7 | 3.3 | 23.1 | 22.7 |
| c07_before_after | 93.1 | 3.2 | 23.4 | 23.4 |
| c08_scalar_share | 91.1 | 3.0 | 23.1 | 23.0 |
| c09_union_all | 92.9 | 3.0 | 23.4 | 21.8 |
| c10_day_region_grid | 89.9 | 3.1 | 22.6 | 22.6 |
| c11_star_month | 91.2 | 3.4 | 23.7 | 22.0 |
| c12_distinct | 92.4 | 3.1 | 22.8 | 22.9 |
| c13_id_range | 91.1 | 2.9 | 23.3 | 22.4 |
| c14_customer_history | 93.4 | 3.1 | 22.5 | 22.6 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


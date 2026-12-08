# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 502.0 | 9.6 | 190.8 | 160.2 | **2.63×** | 8.8 · 1327.1 · 22.3 · 18.7 |
| 8 | 937.5 | 15.2 | 293.5 | 282.4 | **3.19×** | 28.4 · 6094.8 · 133.1 · 66.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 66.0 | 1.2 | 20.5 | 19.8 |
| c02_store_pivot | 66.0 | 1.1 | 21.8 | 20.2 |
| c03_margin_top | 66.3 | 1.1 | 21.1 | 20.3 |
| c04_having_band | 67.6 | 1.2 | 20.6 | 20.5 |
| c05_nested_in | 65.7 | 1.1 | 20.7 | 20.3 |
| c06_churn_not_in | 66.7 | 1.1 | 20.8 | 20.0 |
| c07_before_after | 67.5 | 1.0 | 19.9 | 20.3 |
| c08_scalar_share | 65.6 | 1.0 | 21.3 | 19.4 |
| c09_union_all | 67.2 | 1.1 | 20.6 | 19.9 |
| c10_day_region_grid | 65.4 | 0.9 | 20.7 | 20.8 |
| c11_star_month | 66.5 | 1.0 | 20.8 | 19.3 |
| c12_distinct | 67.6 | 1.1 | 21.1 | 19.8 |
| c13_id_range | 67.5 | 1.1 | 21.1 | 20.3 |
| c14_customer_history | 66.8 | 1.1 | 20.7 | 20.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 13.5 | 827.4 |
| IRDB | 45.8 | 178.2 |
| IRDB, no subquery cache | 59.7 | 137.2 |
| RAMSQL | 488.3 | 8.8 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 655.8 | 12.1 | 203.1 | 177.6 | **3.23×** | 7.2 · 974.8 · 22.3 · 18.2 |
| 8 | 1,293.5 | 18.5 | 309.1 | 287.0 | **4.18×** | 16.6 · 4784.1 · 105.5 · 63.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 91.4 | 1.4 | 22.1 | 20.8 |
| c02_store_pivot | 92.7 | 1.3 | 22.4 | 19.8 |
| c03_margin_top | 92.5 | 1.6 | 22.0 | 20.4 |
| c04_having_band | 91.6 | 1.4 | 22.1 | 20.4 |
| c05_nested_in | 92.0 | 1.4 | 22.0 | 20.5 |
| c06_churn_not_in | 92.6 | 1.3 | 21.7 | 20.7 |
| c07_before_after | 93.1 | 1.3 | 21.7 | 20.0 |
| c08_scalar_share | 92.0 | 1.3 | 21.8 | 20.1 |
| c09_union_all | 92.6 | 1.2 | 21.5 | 21.0 |
| c10_day_region_grid | 91.3 | 1.5 | 22.1 | 20.9 |
| c11_star_month | 91.8 | 1.3 | 22.3 | 21.0 |
| c12_distinct | 92.0 | 1.2 | 22.1 | 20.0 |
| c13_id_range | 91.7 | 1.3 | 22.5 | 20.1 |
| c14_customer_history | 92.7 | 1.3 | 21.9 | 20.7 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 13.3 | 1065.0 |
| IRDB | 61.2 | 137.2 |
| IRDB, no subquery cache | 65.2 | 123.9 |
| RAMSQL | 640.6 | 7.1 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


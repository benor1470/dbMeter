# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 664.3 | 13.8 | 201.4 | 166.2 | **3.30×** | 7.0 · 942.1 · 20.7 · 18.2 |
| 8 | 1,291.3 | 17.8 | 304.6 | 293.4 | **4.24×** | 19.2 · 5046.3 · 103.4 · 62.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 92.0 | 1.2 | 21.7 | 20.7 |
| c02_store_pivot | 93.1 | 1.3 | 21.8 | 20.9 |
| c03_margin_top | 93.8 | 1.2 | 22.0 | 21.2 |
| c04_having_band | 92.8 | 1.5 | 21.5 | 20.6 |
| c05_nested_in | 94.1 | 1.6 | 22.1 | 19.9 |
| c06_churn_not_in | 90.7 | 1.2 | 22.0 | 20.6 |
| c07_before_after | 92.1 | 1.5 | 21.4 | 21.0 |
| c08_scalar_share | 91.2 | 1.5 | 21.2 | 21.1 |
| c09_union_all | 92.4 | 1.3 | 21.8 | 21.0 |
| c10_day_region_grid | 91.3 | 1.3 | 21.6 | 20.3 |
| c11_star_month | 91.7 | 1.3 | 22.0 | 20.4 |
| c12_distinct | 91.7 | 1.4 | 21.6 | 20.9 |
| c13_id_range | 92.4 | 1.4 | 21.6 | 21.2 |
| c14_customer_history | 92.0 | 1.2 | 22.3 | 20.9 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 15.7 | 1024.0 |
| IRDB | 51.6 | 165.9 |
| IRDB, no subquery cache | 60.7 | 121.9 |
| RAMSQL | 639.6 | 7.0 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


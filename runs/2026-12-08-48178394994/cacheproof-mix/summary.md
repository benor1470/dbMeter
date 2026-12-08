# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 444.4 | 8.2 | 167.3 | 148.2 | **2.66×** | 10.6 · 1556.5 · 25.9 · 20.7 |
| 8 | 854.0 | 14.6 | 257.4 | 246.7 | **3.32×** | 26.4 · 7405.6 · 121.9 · 74.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 61.9 | 1.1 | 18.5 | 18.1 |
| c02_store_pivot | 61.4 | 1.0 | 18.3 | 17.9 |
| c03_margin_top | 61.2 | 1.1 | 18.6 | 17.8 |
| c04_having_band | 60.8 | 1.0 | 18.9 | 17.1 |
| c05_nested_in | 60.2 | 1.1 | 18.4 | 17.7 |
| c06_churn_not_in | 60.3 | 1.0 | 17.8 | 17.5 |
| c07_before_after | 61.3 | 1.1 | 17.7 | 17.7 |
| c08_scalar_share | 61.1 | 1.1 | 18.6 | 17.6 |
| c09_union_all | 61.5 | 1.0 | 18.3 | 17.7 |
| c10_day_region_grid | 61.0 | 1.2 | 18.2 | 17.4 |
| c11_star_month | 60.9 | 1.2 | 18.8 | 17.5 |
| c12_distinct | 59.6 | 1.1 | 18.8 | 17.3 |
| c13_id_range | 61.3 | 1.0 | 18.1 | 17.9 |
| c14_customer_history | 60.5 | 1.2 | 18.7 | 17.7 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 10.1 | 1753.1 |
| IRDB | 30.0 | 315.4 |
| IRDB, no subquery cache | 33.6 | 290.8 |
| RAMSQL | 412.9 | 10.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


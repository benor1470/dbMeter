# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.7 | 13.6 | 269.4 | 209.6 | 0.03× | 503.8 · 909.3 · 15.2 · 14.7 |
| 8 | 21.0 | 18.6 | 394.3 | 362.6 | 0.05× | 1556.5 · 4653.1 · 130.0 · 53.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 1.7 | 1.3 | 28.0 | 26.0 |
| c02_store_pivot | 1.5 | 1.4 | 28.1 | 25.4 |
| c03_margin_top | 1.6 | 1.2 | 29.1 | 26.5 |
| c04_having_band | 1.6 | 1.3 | 28.0 | 25.6 |
| c05_nested_in | 1.3 | 1.3 | 28.9 | 25.8 |
| c06_churn_not_in | 1.4 | 1.0 | 28.1 | 25.8 |
| c07_before_after | 1.6 | 1.4 | 28.7 | 26.1 |
| c08_scalar_share | 1.6 | 1.2 | 28.1 | 26.3 |
| c09_union_all | 1.5 | 1.4 | 28.9 | 26.3 |
| c10_day_region_grid | 1.5 | 1.4 | 27.6 | 26.0 |
| c11_star_month | 1.5 | 1.6 | 27.7 | 25.4 |
| c12_distinct | 1.3 | 1.2 | 28.9 | 25.5 |
| c13_id_range | 1.6 | 1.3 | 28.3 | 25.7 |
| c14_customer_history | 1.5 | 1.3 | 28.5 | 26.8 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 12.4 | 1040.4 |
| IRDB | 110.8 | 70.7 |
| IRDB, no subquery cache | 111.2 | 65.0 |
| RAMSQL | 6.5 | 503.8 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


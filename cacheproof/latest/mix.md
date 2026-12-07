# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 6.4 | 12.1 | 201.8 | 180.9 | 0.03× | 696.3 · 991.2 · 21.8 · 18.2 |
| 8 | 17.9 | 18.7 | 302.8 | 295.9 | 0.06× | 1851.4 · 4784.1 · 111.6 · 63.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 1.3 | 1.3 | 22.2 | 21.3 |
| c02_store_pivot | 1.4 | 1.3 | 21.8 | 20.7 |
| c03_margin_top | 1.2 | 1.3 | 21.5 | 21.0 |
| c04_having_band | 1.3 | 1.3 | 22.6 | 21.1 |
| c05_nested_in | 1.2 | 1.3 | 21.8 | 21.7 |
| c06_churn_not_in | 1.4 | 1.2 | 21.2 | 20.6 |
| c07_before_after | 1.2 | 1.4 | 20.8 | 21.2 |
| c08_scalar_share | 1.2 | 1.4 | 21.4 | 20.6 |
| c09_union_all | 1.4 | 1.4 | 22.4 | 21.1 |
| c10_day_region_grid | 1.1 | 1.2 | 21.5 | 21.0 |
| c11_star_month | 1.1 | 1.2 | 21.4 | 21.4 |
| c12_distinct | 1.2 | 1.3 | 21.5 | 21.5 |
| c13_id_range | 1.5 | 1.4 | 22.0 | 21.9 |
| c14_customer_history | 1.4 | 1.3 | 21.6 | 21.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 16.3 | 958.5 |
| IRDB | 53.5 | 149.5 |
| IRDB, no subquery cache | 76.5 | 119.8 |
| RAMSQL | 6.8 | 712.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


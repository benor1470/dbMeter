# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 15.7 | 35.5 | 300.0 | 300.8 | 0.05× | 4653.1 · 3440.6 · 223.2 · 145.4 |
| 48 | 15.9 | 44.2 | 311.1 | 311.9 | 0.05× | 7536.6 · 2916.4 · 340.0 · 266.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 1.2 | 3.1 | 21.4 | 21.4 |
| c02_store_pivot | 1.1 | 3.2 | 21.7 | 21.5 |
| c03_margin_top | 1.0 | 3.1 | 22.5 | 22.9 |
| c04_having_band | 1.2 | 3.1 | 21.8 | 23.1 |
| c05_nested_in | 1.4 | 3.2 | 22.6 | 22.4 |
| c06_churn_not_in | 1.2 | 3.2 | 22.2 | 22.8 |
| c07_before_after | 1.0 | 3.1 | 22.1 | 22.2 |
| c08_scalar_share | 1.1 | 3.3 | 22.0 | 21.3 |
| c09_union_all | 1.2 | 2.9 | 22.5 | 22.8 |
| c10_day_region_grid | 1.1 | 3.1 | 22.3 | 21.5 |
| c11_star_month | 1.1 | 3.1 | 22.2 | 22.3 |
| c12_distinct | 1.2 | 3.0 | 23.0 | 22.8 |
| c13_id_range | 1.1 | 2.9 | 22.8 | 21.8 |
| c14_customer_history | 1.2 | 2.9 | 22.0 | 22.6 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


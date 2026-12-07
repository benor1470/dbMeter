# Cache-proof comparison: a new, verified answer for every execution

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 6.3 | 11.7 | 203.1 | 180.9 | 0.03× | 696.3 · 1065.0 · 21.2 · 17.7 |
| 8 | 16.5 | 17.8 | 306.9 | 301.4 | 0.05× | 1982.5 · 5046.3 · 113.7 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 1.2 | 1.4 | 21.3 | 21.5 |
| c02_store_pivot | 1.2 | 1.2 | 22.0 | 21.9 |
| c03_margin_top | 1.2 | 1.2 | 22.1 | 21.1 |
| c04_having_band | 1.0 | 1.4 | 21.0 | 20.9 |
| c05_nested_in | 1.3 | 1.2 | 21.4 | 21.1 |
| c06_churn_not_in | 1.2 | 1.2 | 21.7 | 21.0 |
| c07_before_after | 1.1 | 1.5 | 22.6 | 21.7 |
| c08_scalar_share | 1.2 | 1.3 | 22.4 | 21.5 |
| c09_union_all | 1.3 | 1.3 | 21.6 | 21.5 |
| c10_day_region_grid | 1.2 | 1.1 | 22.5 | 21.8 |
| c11_star_month | 1.2 | 1.3 | 21.9 | 21.8 |
| c12_distinct | 1.0 | 1.2 | 21.4 | 22.5 |
| c13_id_range | 1.2 | 1.3 | 22.1 | 22.0 |
| c14_customer_history | 1.2 | 1.4 | 21.3 | 21.8 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


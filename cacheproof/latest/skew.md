# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 11.2 | 14.9 | 259.0 | 253.1 | 0.04× | 2523.1 · 6357.0 · 119.8 · 66.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 0.8 | 0.9 | 18.6 | 17.2 |
| c02_store_pivot | 0.8 | 1.0 | 18.6 | 18.5 |
| c03_margin_top | 0.8 | 1.0 | 18.4 | 17.6 |
| c04_having_band | 0.9 | 0.9 | 18.7 | 18.6 |
| c05_nested_in | 0.9 | 0.9 | 17.9 | 18.0 |
| c06_churn_not_in | 0.8 | 0.9 | 18.1 | 18.0 |
| c07_before_after | 0.8 | 1.0 | 18.8 | 18.5 |
| c08_scalar_share | 0.7 | 1.0 | 18.4 | 18.4 |
| c09_union_all | 0.8 | 0.9 | 18.0 | 17.6 |
| c10_day_region_grid | 0.7 | 0.9 | 17.9 | 17.9 |
| c11_star_month | 0.9 | 0.8 | 17.9 | 18.6 |
| c12_distinct | 0.8 | 1.0 | 18.1 | 18.2 |
| c13_id_range | 0.8 | 1.1 | 17.9 | 18.1 |
| c14_customer_history | 0.8 | 1.1 | 17.8 | 16.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


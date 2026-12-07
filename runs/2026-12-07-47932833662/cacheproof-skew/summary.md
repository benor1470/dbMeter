# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 19.8 | 18.6 | 298.8 | 335.4 | 0.07× | 1654.8 · 5177.3 · 141.3 · 53.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 1.5 | 1.2 | 21.4 | 22.8 |
| c02_store_pivot | 1.5 | 1.2 | 21.3 | 23.9 |
| c03_margin_top | 1.6 | 1.4 | 21.6 | 24.1 |
| c04_having_band | 1.3 | 1.2 | 22.0 | 22.8 |
| c05_nested_in | 1.3 | 1.5 | 20.9 | 23.7 |
| c06_churn_not_in | 1.3 | 1.3 | 22.2 | 24.2 |
| c07_before_after | 1.3 | 1.5 | 21.0 | 24.4 |
| c08_scalar_share | 1.4 | 1.3 | 21.5 | 23.3 |
| c09_union_all | 1.4 | 1.3 | 22.2 | 23.7 |
| c10_day_region_grid | 1.4 | 1.2 | 21.7 | 23.4 |
| c11_star_month | 1.3 | 1.4 | 21.0 | 23.8 |
| c12_distinct | 1.5 | 1.3 | 21.5 | 24.0 |
| c13_id_range | 1.4 | 1.5 | 21.3 | 23.3 |
| c14_customer_history | 1.4 | 1.3 | 21.0 | 24.5 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


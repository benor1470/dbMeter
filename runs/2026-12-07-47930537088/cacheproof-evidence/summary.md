# Cache-proof comparison: a new, verified answer for every execution

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 1 trial(s) of 3 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 401.9 | 18.0 | 38.9 | 41.5 | **10.34×** | 11.9 · 161.8 · 174.1 · 170.0 |
| 8 | 732.5 | 24.1 | 69.3 | 65.8 | **10.57×** | 28.4 · 754.9 · 206.8 · 274.4 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 54.2 | 1.2 | 6.6 | 4.9 |
| c02_store_pivot | 53.8 | 0.9 | 4.3 | 4.9 |
| c03_margin_top | 50.5 | 2.2 | 6.3 | 4.9 |
| c04_having_band | 51.8 | 1.2 | 4.0 | 6.2 |
| c05_nested_in | 59.5 | 3.4 | 4.3 | 6.2 |
| c06_churn_not_in | 43.2 | 0.3 | 5.6 | 5.9 |
| c07_before_after | 52.8 | 2.2 | 5.6 | 3.3 |
| c08_scalar_share | 49.2 | 3.1 | 4.3 | 5.9 |
| c09_union_all | 51.5 | 1.9 | 4.0 | 7.2 |
| c10_day_region_grid | 56.2 | 0.9 | 4.9 | 2.3 |
| c11_star_month | 55.8 | 1.5 | 4.9 | 4.2 |
| c12_distinct | 54.2 | 2.2 | 5.3 | 2.6 |
| c13_id_range | 49.9 | 1.5 | 4.0 | 4.2 |
| c14_customer_history | 49.9 | 1.5 | 5.3 | 3.3 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


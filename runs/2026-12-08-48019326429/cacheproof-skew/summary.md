# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,391.6 | 18.4 | 281.8 | 292.3 | **4.94×** | 18.7 · 4784.1 · 149.5 · 57.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 100.6 | 1.5 | 20.4 | 20.1 |
| c02_store_pivot | 98.1 | 1.2 | 19.4 | 22.1 |
| c03_margin_top | 98.5 | 1.5 | 20.2 | 21.5 |
| c04_having_band | 98.9 | 1.4 | 19.7 | 20.9 |
| c05_nested_in | 100.2 | 1.4 | 19.9 | 20.7 |
| c06_churn_not_in | 100.6 | 1.3 | 19.4 | 20.8 |
| c07_before_after | 99.5 | 1.4 | 20.2 | 21.1 |
| c08_scalar_share | 97.8 | 1.4 | 19.6 | 19.9 |
| c09_union_all | 100.0 | 1.4 | 19.6 | 20.6 |
| c10_day_region_grid | 100.0 | 1.3 | 19.8 | 21.4 |
| c11_star_month | 100.2 | 1.3 | 20.0 | 20.7 |
| c12_distinct | 98.3 | 1.1 | 20.0 | 21.0 |
| c13_id_range | 98.6 | 1.4 | 20.0 | 20.4 |
| c14_customer_history | 99.1 | 1.3 | 20.7 | 20.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


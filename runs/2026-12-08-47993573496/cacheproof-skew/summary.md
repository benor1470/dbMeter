# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,272.8 | 16.6 | 283.9 | 289.8 | **4.48×** | 20.2 · 5439.5 · 105.5 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 91.4 | 1.3 | 20.6 | 20.4 |
| c02_store_pivot | 90.7 | 1.4 | 20.0 | 20.7 |
| c03_margin_top | 91.4 | 1.3 | 20.4 | 20.8 |
| c04_having_band | 92.1 | 1.1 | 20.4 | 20.1 |
| c05_nested_in | 90.9 | 1.2 | 19.7 | 21.1 |
| c06_churn_not_in | 90.3 | 1.1 | 20.3 | 20.4 |
| c07_before_after | 91.4 | 1.0 | 20.5 | 21.0 |
| c08_scalar_share | 90.6 | 1.1 | 19.4 | 20.7 |
| c09_union_all | 91.2 | 1.3 | 19.4 | 21.2 |
| c10_day_region_grid | 91.5 | 1.1 | 20.1 | 21.6 |
| c11_star_month | 91.5 | 1.1 | 19.7 | 20.8 |
| c12_distinct | 89.3 | 1.0 | 19.9 | 20.8 |
| c13_id_range | 90.1 | 1.1 | 19.8 | 20.6 |
| c14_customer_history | 90.2 | 1.2 | 19.9 | 20.3 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


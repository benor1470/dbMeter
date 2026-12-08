# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 912.4 | 12.3 | 250.3 | 250.1 | **3.65×** | 27.4 · 7929.9 · 130.0 · 68.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 65.9 | 0.8 | 17.4 | 17.4 |
| c02_store_pivot | 63.5 | 0.9 | 17.6 | 18.0 |
| c03_margin_top | 64.3 | 0.9 | 18.0 | 17.4 |
| c04_having_band | 65.9 | 0.9 | 17.8 | 17.3 |
| c05_nested_in | 65.6 | 1.0 | 17.7 | 17.4 |
| c06_churn_not_in | 64.7 | 0.9 | 17.6 | 17.6 |
| c07_before_after | 64.8 | 0.9 | 17.3 | 17.8 |
| c08_scalar_share | 64.8 | 1.0 | 17.3 | 18.2 |
| c09_union_all | 65.7 | 0.9 | 17.7 | 17.6 |
| c10_day_region_grid | 65.1 | 0.9 | 17.8 | 17.5 |
| c11_star_month | 66.2 | 0.8 | 18.2 | 18.0 |
| c12_distinct | 66.3 | 0.8 | 18.2 | 18.2 |
| c13_id_range | 64.0 | 0.8 | 17.4 | 17.6 |
| c14_customer_history | 65.5 | 0.9 | 18.4 | 17.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


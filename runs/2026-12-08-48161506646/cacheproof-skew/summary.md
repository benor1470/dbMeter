# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,362.3 | 17.0 | 277.9 | 283.6 | **4.90×** | 15.0 · 5177.3 · 130.0 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 95.7 | 1.1 | 19.6 | 20.2 |
| c02_store_pivot | 96.5 | 1.4 | 19.4 | 20.4 |
| c03_margin_top | 97.8 | 1.2 | 19.3 | 20.2 |
| c04_having_band | 96.2 | 1.1 | 20.1 | 20.6 |
| c05_nested_in | 99.1 | 1.2 | 19.6 | 18.9 |
| c06_churn_not_in | 96.9 | 1.3 | 20.4 | 19.8 |
| c07_before_after | 96.6 | 1.3 | 19.8 | 20.0 |
| c08_scalar_share | 99.3 | 1.2 | 20.1 | 20.2 |
| c09_union_all | 98.5 | 1.3 | 19.9 | 20.2 |
| c10_day_region_grid | 96.8 | 1.3 | 19.8 | 20.2 |
| c11_star_month | 96.9 | 1.1 | 19.2 | 21.0 |
| c12_distinct | 96.3 | 1.2 | 20.7 | 20.0 |
| c13_id_range | 97.0 | 1.2 | 19.7 | 20.7 |
| c14_customer_history | 96.2 | 1.2 | 20.3 | 20.0 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


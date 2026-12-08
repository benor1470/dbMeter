# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,340.2 | 18.9 | 280.1 | 293.0 | **4.78×** | 17.7 · 5046.3 · 111.6 · 57.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 95.9 | 1.3 | 20.6 | 20.9 |
| c02_store_pivot | 93.8 | 1.4 | 20.2 | 20.5 |
| c03_margin_top | 95.7 | 1.3 | 19.8 | 20.9 |
| c04_having_band | 95.3 | 1.3 | 21.0 | 20.9 |
| c05_nested_in | 98.1 | 1.4 | 19.1 | 20.6 |
| c06_churn_not_in | 94.0 | 1.3 | 19.6 | 20.9 |
| c07_before_after | 95.2 | 1.3 | 20.5 | 21.3 |
| c08_scalar_share | 96.4 | 1.1 | 20.3 | 20.0 |
| c09_union_all | 95.3 | 1.5 | 20.5 | 20.3 |
| c10_day_region_grid | 97.4 | 1.4 | 20.2 | 21.2 |
| c11_star_month | 96.5 | 1.4 | 19.6 | 20.6 |
| c12_distinct | 95.4 | 1.3 | 20.5 | 21.0 |
| c13_id_range | 94.7 | 1.3 | 19.9 | 21.2 |
| c14_customer_history | 95.2 | 1.4 | 20.1 | 21.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


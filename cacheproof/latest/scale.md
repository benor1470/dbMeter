# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 334.5 | 8.5 | 124.3 | 133.9 | **2.69×** | 66.6 · 2719.7 · 149.5 · 119.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 23.0 | 0.7 | 9.0 | 9.2 |
| c02_store_pivot | 23.6 | 0.6 | 9.3 | 10.0 |
| c03_margin_top | 24.2 | 0.6 | 8.9 | 9.8 |
| c04_having_band | 23.8 | 0.7 | 9.1 | 8.9 |
| c05_nested_in | 23.8 | 0.7 | 8.7 | 9.7 |
| c06_churn_not_in | 24.6 | 0.5 | 8.7 | 9.5 |
| c07_before_after | 23.8 | 0.7 | 8.7 | 9.6 |
| c08_scalar_share | 23.8 | 0.5 | 8.9 | 9.4 |
| c09_union_all | 23.5 | 0.7 | 9.0 | 9.4 |
| c10_day_region_grid | 24.2 | 0.6 | 9.0 | 9.5 |
| c11_star_month | 23.3 | 0.6 | 8.6 | 9.4 |
| c12_distinct | 23.8 | 0.6 | 8.9 | 8.9 |
| c13_id_range | 23.7 | 0.6 | 9.2 | 9.5 |
| c14_customer_history | 24.1 | 0.6 | 9.0 | 9.5 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


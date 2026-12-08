# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 358.6 | 8.6 | 121.1 | 135.3 | **2.96×** | 62.0 · 2916.4 · 145.4 · 117.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 25.3 | 0.6 | 8.7 | 9.7 |
| c02_store_pivot | 25.5 | 0.6 | 8.5 | 9.8 |
| c03_margin_top | 25.3 | 0.6 | 8.7 | 9.0 |
| c04_having_band | 25.7 | 0.6 | 8.3 | 9.5 |
| c05_nested_in | 26.0 | 0.6 | 8.6 | 9.0 |
| c06_churn_not_in | 25.9 | 0.6 | 8.4 | 9.2 |
| c07_before_after | 25.4 | 0.6 | 8.5 | 9.3 |
| c08_scalar_share | 25.7 | 0.6 | 8.9 | 9.4 |
| c09_union_all | 25.7 | 0.6 | 8.8 | 9.9 |
| c10_day_region_grid | 25.7 | 0.6 | 8.8 | 9.4 |
| c11_star_month | 26.4 | 0.6 | 8.3 | 9.5 |
| c12_distinct | 25.6 | 0.5 | 8.8 | 9.9 |
| c13_id_range | 25.7 | 0.6 | 9.2 | 9.9 |
| c14_customer_history | 25.4 | 0.7 | 8.3 | 9.1 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


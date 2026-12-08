# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 330.0 | 8.5 | 123.4 | 132.7 | **2.68×** | 70.7 · 2785.3 · 153.6 · 123.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 22.6 | 0.6 | 8.9 | 9.6 |
| c02_store_pivot | 24.0 | 0.5 | 8.4 | 9.5 |
| c03_margin_top | 23.4 | 0.6 | 8.5 | 9.2 |
| c04_having_band | 23.8 | 0.6 | 9.0 | 9.5 |
| c05_nested_in | 23.7 | 0.6 | 8.6 | 9.4 |
| c06_churn_not_in | 24.7 | 0.7 | 9.1 | 9.2 |
| c07_before_after | 23.3 | 0.6 | 8.5 | 9.1 |
| c08_scalar_share | 24.1 | 0.6 | 8.8 | 9.1 |
| c09_union_all | 23.3 | 0.6 | 9.0 | 10.1 |
| c10_day_region_grid | 23.8 | 0.5 | 8.7 | 9.3 |
| c11_star_month | 23.5 | 0.6 | 9.0 | 9.3 |
| c12_distinct | 23.5 | 0.7 | 8.5 | 9.3 |
| c13_id_range | 23.6 | 0.7 | 8.7 | 9.7 |
| c14_customer_history | 23.9 | 0.6 | 8.5 | 9.1 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


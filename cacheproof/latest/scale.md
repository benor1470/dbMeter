# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 353.0 | 9.0 | 125.6 | 136.7 | **2.81×** | 66.6 · 2588.7 · 141.3 · 119.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 24.7 | 0.6 | 9.3 | 9.4 |
| c02_store_pivot | 25.7 | 0.6 | 8.8 | 9.3 |
| c03_margin_top | 25.1 | 0.6 | 8.8 | 9.1 |
| c04_having_band | 24.9 | 0.7 | 8.9 | 9.5 |
| c05_nested_in | 25.3 | 0.6 | 9.1 | 10.1 |
| c06_churn_not_in | 24.8 | 0.7 | 8.8 | 9.4 |
| c07_before_after | 25.4 | 0.5 | 8.8 | 10.2 |
| c08_scalar_share | 24.9 | 0.7 | 8.7 | 10.0 |
| c09_union_all | 25.4 | 0.7 | 9.0 | 9.8 |
| c10_day_region_grid | 25.3 | 0.5 | 9.5 | 9.3 |
| c11_star_month | 24.7 | 0.5 | 8.7 | 9.8 |
| c12_distinct | 25.0 | 0.7 | 8.8 | 9.8 |
| c13_id_range | 25.7 | 0.7 | 9.0 | 9.6 |
| c14_customer_history | 24.9 | 0.5 | 8.9 | 9.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


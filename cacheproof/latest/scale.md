# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 238.1 | 5.6 | 97.7 | 102.7 | **2.44×** | 113.7 · 4161.5 · 178.2 · 161.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 17.0 | 0.3 | 6.6 | 7.2 |
| c02_store_pivot | 16.9 | 0.5 | 6.6 | 6.6 |
| c03_margin_top | 17.2 | 0.4 | 6.5 | 7.4 |
| c04_having_band | 17.0 | 0.4 | 6.6 | 7.2 |
| c05_nested_in | 17.2 | 0.5 | 7.0 | 7.0 |
| c06_churn_not_in | 16.8 | 0.3 | 6.8 | 7.6 |
| c07_before_after | 17.0 | 0.4 | 7.0 | 6.9 |
| c08_scalar_share | 17.1 | 0.5 | 6.9 | 7.2 |
| c09_union_all | 16.9 | 0.3 | 7.1 | 7.7 |
| c10_day_region_grid | 16.5 | 0.4 | 7.3 | 7.3 |
| c11_star_month | 17.6 | 0.3 | 6.8 | 7.3 |
| c12_distinct | 16.5 | 0.4 | 6.5 | 7.1 |
| c13_id_range | 17.3 | 0.4 | 6.6 | 7.2 |
| c14_customer_history | 17.1 | 0.4 | 6.7 | 7.0 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


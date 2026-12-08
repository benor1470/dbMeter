# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 299.5 | 9.2 | 150.4 | 145.8 | 1.99× | 78.8 · 2981.9 · 128.0 · 113.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 21.9 | 0.6 | 10.9 | 10.8 |
| c02_store_pivot | 21.1 | 0.5 | 10.8 | 10.5 |
| c03_margin_top | 20.8 | 0.6 | 10.6 | 11.2 |
| c04_having_band | 21.3 | 0.6 | 11.0 | 10.5 |
| c05_nested_in | 21.2 | 0.6 | 10.7 | 10.5 |
| c06_churn_not_in | 20.7 | 0.8 | 10.7 | 10.2 |
| c07_before_after | 21.0 | 0.7 | 10.8 | 10.8 |
| c08_scalar_share | 21.4 | 0.6 | 10.6 | 10.4 |
| c09_union_all | 21.1 | 0.5 | 10.8 | 10.6 |
| c10_day_region_grid | 21.4 | 0.7 | 10.9 | 10.6 |
| c11_star_month | 21.3 | 0.6 | 9.9 | 11.2 |
| c12_distinct | 21.1 | 0.7 | 10.4 | 10.5 |
| c13_id_range | 21.7 | 0.6 | 10.5 | 10.3 |
| c14_customer_history | 21.7 | 0.7 | 10.6 | 10.5 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


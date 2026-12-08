# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 213.1 | 8.7 | 125.0 | 132.1 | 1.70× | 97.3 · 2654.2 · 149.5 · 119.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 14.6 | 0.6 | 8.7 | 9.4 |
| c02_store_pivot | 14.9 | 0.5 | 9.0 | 9.5 |
| c03_margin_top | 15.0 | 0.7 | 8.8 | 9.1 |
| c04_having_band | 15.1 | 0.7 | 8.7 | 9.5 |
| c05_nested_in | 14.7 | 0.6 | 8.8 | 9.5 |
| c06_churn_not_in | 15.1 | 0.5 | 8.7 | 9.1 |
| c07_before_after | 15.1 | 0.7 | 8.6 | 9.2 |
| c08_scalar_share | 15.3 | 0.8 | 9.0 | 9.3 |
| c09_union_all | 15.4 | 0.7 | 8.9 | 9.4 |
| c10_day_region_grid | 15.6 | 0.6 | 8.6 | 9.1 |
| c11_star_month | 15.0 | 0.5 | 8.3 | 9.3 |
| c12_distinct | 16.0 | 0.7 | 9.0 | 9.6 |
| c13_id_range | 15.4 | 0.7 | 8.8 | 9.0 |
| c14_customer_history | 14.8 | 0.6 | 8.5 | 9.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key a595f26cb5c3)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 3502e09e807b)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 2b1abe42c524)


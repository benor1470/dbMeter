# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 385.3 | 8.8 | 125.1 | 135.2 | **3.08×** | 52.7 · 2588.7 · 149.5 · 117.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 26.7 | 0.6 | 9.2 | 9.6 |
| c02_store_pivot | 28.5 | 0.7 | 8.9 | 9.5 |
| c03_margin_top | 27.7 | 0.7 | 8.9 | 9.1 |
| c04_having_band | 26.9 | 0.6 | 8.3 | 9.7 |
| c05_nested_in | 27.4 | 0.6 | 8.5 | 9.3 |
| c06_churn_not_in | 27.4 | 0.5 | 8.9 | 9.4 |
| c07_before_after | 27.6 | 0.6 | 8.7 | 9.5 |
| c08_scalar_share | 27.3 | 0.5 | 8.7 | 9.4 |
| c09_union_all | 27.7 | 0.6 | 9.0 | 9.5 |
| c10_day_region_grid | 27.8 | 0.6 | 8.9 | 9.9 |
| c11_star_month | 28.7 | 0.6 | 9.1 | 9.1 |
| c12_distinct | 27.9 | 0.5 | 8.3 | 9.6 |
| c13_id_range | 27.3 | 0.7 | 8.9 | 9.6 |
| c14_customer_history | 27.5 | 0.6 | 8.7 | 9.7 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 9f1f028b292c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 94ceb2b929f0)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 80c930b50f9d)


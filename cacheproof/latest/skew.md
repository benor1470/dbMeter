# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,161.1 | 16.7 | 304.9 | 334.8 | **3.81×** | 22.8 · 5439.5 · 182.3 · 54.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 83.5 | 1.0 | 21.6 | 23.6 |
| c02_store_pivot | 83.6 | 1.3 | 21.5 | 24.4 |
| c03_margin_top | 83.7 | 1.1 | 21.3 | 24.0 |
| c04_having_band | 84.0 | 1.2 | 23.0 | 24.6 |
| c05_nested_in | 82.5 | 1.3 | 21.7 | 24.5 |
| c06_churn_not_in | 82.7 | 1.3 | 22.3 | 23.8 |
| c07_before_after | 83.6 | 1.3 | 22.5 | 23.7 |
| c08_scalar_share | 82.3 | 1.2 | 22.5 | 24.2 |
| c09_union_all | 83.1 | 1.2 | 21.2 | 24.6 |
| c10_day_region_grid | 83.1 | 1.2 | 22.2 | 23.5 |
| c11_star_month | 83.3 | 1.3 | 21.6 | 24.0 |
| c12_distinct | 82.2 | 1.3 | 22.3 | 24.2 |
| c13_id_range | 82.2 | 1.2 | 21.3 | 23.8 |
| c14_customer_history | 83.8 | 1.1 | 22.2 | 24.2 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 93ff1854a53d)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 2013ad76dc84)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 7ced89004fd4)


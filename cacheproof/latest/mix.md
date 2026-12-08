# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 461.0 | 8.5 | 165.8 | 144.3 | **2.78×** | 9.9 · 1622.0 · 24.8 · 21.8 |
| 8 | 834.8 | 14.4 | 254.5 | 242.9 | **3.28×** | 29.4 · 7667.7 · 119.8 · 76.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 59.5 | 1.0 | 17.9 | 17.8 |
| c02_store_pivot | 58.8 | 1.0 | 17.7 | 16.9 |
| c03_margin_top | 58.5 | 1.0 | 17.8 | 17.2 |
| c04_having_band | 60.2 | 1.0 | 18.4 | 17.2 |
| c05_nested_in | 60.2 | 1.1 | 17.7 | 17.2 |
| c06_churn_not_in | 61.1 | 1.1 | 17.9 | 17.2 |
| c07_before_after | 60.4 | 1.0 | 18.6 | 17.3 |
| c08_scalar_share | 58.4 | 1.0 | 18.0 | 18.1 |
| c09_union_all | 59.3 | 0.9 | 17.8 | 17.7 |
| c10_day_region_grid | 58.7 | 1.1 | 17.7 | 16.9 |
| c11_star_month | 60.9 | 1.1 | 18.4 | 16.8 |
| c12_distinct | 59.7 | 1.0 | 18.8 | 16.6 |
| c13_id_range | 60.5 | 1.0 | 18.9 | 18.4 |
| c14_customer_history | 60.2 | 0.9 | 18.1 | 17.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| RAMSQL | 434.5 | 11.1 |
| PostgreSQL | 10.2 | 1753.1 |
| IRDB | 28.8 | 290.8 |
| IRDB, no subquery cache | 30.4 | 299.0 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 3cf95da1267c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 8643af4276f0)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 66babfdd743e)


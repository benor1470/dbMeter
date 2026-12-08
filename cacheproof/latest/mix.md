# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 444.6 | 12.1 | 201.8 | 180.9 | **2.20×** | 10.6 · 991.2 · 21.8 · 18.2 |
| 8 | 810.7 | 18.7 | 302.8 | 295.9 | **2.68×** | 27.9 · 4784.1 · 111.6 · 63.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 57.8 | 1.3 | 22.2 | 21.3 |
| c02_store_pivot | 58.3 | 1.3 | 21.8 | 20.7 |
| c03_margin_top | 58.2 | 1.3 | 21.5 | 21.0 |
| c04_having_band | 57.3 | 1.3 | 22.6 | 21.1 |
| c05_nested_in | 57.1 | 1.3 | 21.8 | 21.7 |
| c06_churn_not_in | 56.4 | 1.2 | 21.2 | 20.6 |
| c07_before_after | 58.3 | 1.4 | 20.8 | 21.2 |
| c08_scalar_share | 57.5 | 1.4 | 21.4 | 20.6 |
| c09_union_all | 57.4 | 1.4 | 22.4 | 21.1 |
| c10_day_region_grid | 58.0 | 1.2 | 21.5 | 21.0 |
| c11_star_month | 57.9 | 1.2 | 21.4 | 21.4 |
| c12_distinct | 57.5 | 1.3 | 21.5 | 21.5 |
| c13_id_range | 60.0 | 1.4 | 22.0 | 21.9 |
| c14_customer_history | 57.0 | 1.3 | 21.6 | 21.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| RAMSQL | 414.2 | 10.6 |
| PostgreSQL | 16.3 | 958.5 |
| IRDB | 53.5 | 149.5 |
| IRDB, no subquery cache | 76.5 | 119.8 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 2047df127356)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 30fc3a7fb092)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key c39bb4a5fc9c)


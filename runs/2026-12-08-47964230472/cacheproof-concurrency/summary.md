# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 813.2 | 33.8 | 302.9 | 312.2 | **2.68×** | 64.0 · 3702.8 · 235.5 · 141.3 |
| 48 | 805.0 | 42.2 | 311.3 | 325.2 | **2.59×** | 115.7 · 2981.9 · 331.8 · 251.9 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 58.0 | 2.9 | 22.4 | 23.8 |
| c02_store_pivot | 57.2 | 3.0 | 21.9 | 22.9 |
| c03_margin_top | 58.3 | 2.8 | 22.2 | 23.6 |
| c04_having_band | 56.4 | 3.1 | 22.6 | 23.3 |
| c05_nested_in | 56.8 | 2.9 | 22.9 | 23.1 |
| c06_churn_not_in | 56.6 | 2.9 | 22.5 | 23.3 |
| c07_before_after | 58.4 | 3.3 | 22.2 | 22.3 |
| c08_scalar_share | 56.9 | 3.3 | 22.2 | 23.4 |
| c09_union_all | 57.2 | 2.9 | 22.7 | 22.9 |
| c10_day_region_grid | 57.7 | 2.9 | 22.0 | 23.5 |
| c11_star_month | 57.6 | 3.0 | 23.1 | 23.1 |
| c12_distinct | 58.1 | 3.1 | 22.0 | 22.8 |
| c13_id_range | 58.4 | 2.9 | 22.0 | 22.9 |
| c14_customer_history | 58.2 | 3.1 | 22.5 | 23.6 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 201200a63f6b)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 46765f4d317d)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 56639f9110ad)


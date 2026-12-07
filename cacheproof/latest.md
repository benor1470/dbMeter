# Cache-proof comparison: a new, verified answer for every execution

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 1 trial(s) of 3 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.9 | 15.4 | 59.5 | 0.03× | 788.6 · 1416.9 · 109.6 |
| 8 | 9.7 | 30.7 | 96.0 | 0.10× | 2321.0 · 598.0 · 190.5 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB |
| --- | ---: | ---: | ---: |
| c01_cross_grid | 1.1 | 2.6 | 5.6 |
| c02_store_pivot | 0.3 | 2.6 | 8.6 |
| c03_margin_top | 0.5 | 0.6 | 5.0 |
| c04_having_band | 1.1 | 1.9 | 7.6 |
| c05_nested_in | 0.5 | 2.2 | 6.6 |
| c06_churn_not_in | 0.8 | 1.9 | 5.6 |
| c07_before_after | 0.3 | 3.8 | 6.3 |
| c08_scalar_share | 0.8 | 2.6 | 8.9 |
| c09_union_all | 0.8 | 2.2 | 8.3 |
| c10_day_region_grid | 1.1 | 3.2 | 5.9 |
| c11_star_month | 0.5 | 1.3 | 7.9 |
| c12_distinct | 0.8 | 1.6 | 5.9 |
| c13_id_range | 0.8 | 2.9 | 6.3 |
| c14_customer_history | 0.5 | 1.3 | 7.6 |

Ratios are against the faster of PostgreSQL and IRDB; bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47927908327 (key 012e40474beb)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/47927908327 (key 0ed71d586ebd)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/47927908327 (key c6d3f754184e)


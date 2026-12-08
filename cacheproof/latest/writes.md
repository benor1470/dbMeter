# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 809.9 | 15.3 | **52.95×** | 32.0 · 6225.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 58.9 | 1.2 |
| c02_store_pivot | 57.8 | 1.2 |
| c03_margin_top | 57.6 | 1.2 |
| c04_having_band | 59.1 | 0.9 |
| c05_nested_in | 55.9 | 1.2 |
| c06_churn_not_in | 57.7 | 1.1 |
| c07_before_after | 58.1 | 1.0 |
| c08_scalar_share | 58.1 | 1.1 |
| c09_union_all | 57.7 | 1.2 |
| c10_day_region_grid | 58.8 | 1.1 |
| c11_star_month | 57.9 | 1.1 |
| c12_distinct | 57.6 | 1.0 |
| c13_id_range | 57.5 | 1.2 |
| c14_customer_history | 58.5 | 1.1 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 54.4 | 78.8 |
| 8 | PostgreSQL | 1,052.6 | 17.7 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 23d390b58009)


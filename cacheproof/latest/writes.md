# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 743.6 | 17.1 | **43.44×** | 32.5 · 5177.3 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 53.1 | 1.2 |
| c02_store_pivot | 52.3 | 1.3 |
| c03_margin_top | 53.4 | 1.3 |
| c04_having_band | 53.3 | 1.2 |
| c05_nested_in | 52.7 | 1.1 |
| c06_churn_not_in | 53.6 | 1.1 |
| c07_before_after | 53.1 | 1.3 |
| c08_scalar_share | 53.7 | 1.5 |
| c09_union_all | 52.1 | 1.4 |
| c10_day_region_grid | 54.2 | 1.4 |
| c11_star_month | 52.3 | 1.4 |
| c12_distinct | 53.1 | 1.2 |
| c13_id_range | 53.1 | 1.1 |
| c14_customer_history | 52.2 | 1.1 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 47.2 | 87.0 |
| 8 | PostgreSQL | 3,689.9 | 6.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47938628443 (key 898f9178b6f7)


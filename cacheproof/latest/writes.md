# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 974.9 | 15.3 | **63.88×** | 26.4 · 6225.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 70.3 | 1.1 |
| c02_store_pivot | 70.8 | 1.2 |
| c03_margin_top | 67.8 | 1.1 |
| c04_having_band | 68.6 | 1.1 |
| c05_nested_in | 69.2 | 1.1 |
| c06_churn_not_in | 69.6 | 1.2 |
| c07_before_after | 69.8 | 1.2 |
| c08_scalar_share | 69.8 | 1.2 |
| c09_union_all | 71.5 | 1.2 |
| c10_day_region_grid | 68.5 | 1.2 |
| c11_star_month | 70.4 | 1.2 |
| c12_distinct | 69.1 | 0.9 |
| c13_id_range | 71.8 | 1.1 |
| c14_customer_history | 67.7 | 1.1 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 74.3 | 60.9 |
| 8 | PostgreSQL | 3,838.3 | 6.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 9.1 | 15.0 | 0.61× | 3244.0 · 6225.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 0.7 | 1.1 |
| c02_store_pivot | 0.7 | 1.1 |
| c03_margin_top | 0.7 | 0.9 |
| c04_having_band | 0.7 | 1.1 |
| c05_nested_in | 0.7 | 1.1 |
| c06_churn_not_in | 0.7 | 1.2 |
| c07_before_after | 0.6 | 1.0 |
| c08_scalar_share | 0.6 | 1.0 |
| c09_union_all | 0.7 | 1.0 |
| c10_day_region_grid | 0.6 | 1.1 |
| c11_star_month | 0.6 | 1.1 |
| c12_distinct | 0.6 | 1.2 |
| c13_id_range | 0.6 | 1.0 |
| c14_customer_history | 0.6 | 1.1 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 0.8 | 6225.9 |
| 8 | PostgreSQL | 1,855.6 | 8.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


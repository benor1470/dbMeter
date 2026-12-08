# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 937.0 | 17.8 | **52.65×** | 26.9 · 5963.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 69.0 | 1.2 |
| c02_store_pivot | 65.6 | 1.2 |
| c03_margin_top | 66.0 | 1.3 |
| c04_having_band | 67.6 | 1.2 |
| c05_nested_in | 66.5 | 1.4 |
| c06_churn_not_in | 67.1 | 1.3 |
| c07_before_after | 67.2 | 1.2 |
| c08_scalar_share | 67.6 | 1.3 |
| c09_union_all | 68.2 | 1.3 |
| c10_day_region_grid | 66.5 | 1.3 |
| c11_star_month | 64.6 | 1.2 |
| c12_distinct | 67.2 | 1.2 |
| c13_id_range | 66.2 | 1.4 |
| c14_customer_history | 66.9 | 1.3 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 68.4 | 64.0 |
| 8 | PostgreSQL | 3,642.7 | 6.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


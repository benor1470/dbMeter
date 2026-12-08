# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 743.4 | 15.3 | **48.60×** | 35.3 · 6225.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 52.8 | 1.2 |
| c02_store_pivot | 53.1 | 1.2 |
| c03_margin_top | 52.3 | 1.2 |
| c04_having_band | 52.4 | 0.9 |
| c05_nested_in | 52.3 | 1.2 |
| c06_churn_not_in | 52.0 | 1.1 |
| c07_before_after | 52.6 | 1.0 |
| c08_scalar_share | 53.2 | 1.1 |
| c09_union_all | 53.8 | 1.2 |
| c10_day_region_grid | 53.2 | 1.1 |
| c11_star_month | 54.0 | 1.1 |
| c12_distinct | 54.6 | 1.0 |
| c13_id_range | 53.6 | 1.2 |
| c14_customer_history | 54.9 | 1.1 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 45.8 | 91.1 |
| 8 | PostgreSQL | 1,052.6 | 17.7 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 906.1 | 15.3 | **59.18×** | 33.3 · 5832.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 63.6 | 1.3 |
| c02_store_pivot | 63.8 | 1.0 |
| c03_margin_top | 64.1 | 1.3 |
| c04_having_band | 64.6 | 1.2 |
| c05_nested_in | 63.5 | 1.2 |
| c06_churn_not_in | 63.7 | 1.2 |
| c07_before_after | 65.0 | 1.1 |
| c08_scalar_share | 63.3 | 1.3 |
| c09_union_all | 65.3 | 1.3 |
| c10_day_region_grid | 65.1 | 1.2 |
| c11_star_month | 65.7 | 1.1 |
| c12_distinct | 66.2 | 0.9 |
| c13_id_range | 64.6 | 1.3 |
| c14_customer_history | 65.1 | 1.3 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 51.7 | 85.0 |
| 8 | PostgreSQL | 3,641.9 | 6.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


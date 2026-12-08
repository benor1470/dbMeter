# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 646.8 | 14.0 | **46.29×** | 39.4 · 5570.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 46.1 | 0.8 |
| c02_store_pivot | 46.6 | 1.0 |
| c03_margin_top | 45.6 | 0.9 |
| c04_having_band | 46.9 | 1.0 |
| c05_nested_in | 45.5 | 1.0 |
| c06_churn_not_in | 46.4 | 0.9 |
| c07_before_after | 47.2 | 0.9 |
| c08_scalar_share | 45.6 | 1.0 |
| c09_union_all | 46.0 | 1.2 |
| c10_day_region_grid | 46.9 | 0.9 |
| c11_star_month | 46.8 | 0.9 |
| c12_distinct | 44.1 | 1.0 |
| c13_id_range | 45.9 | 0.9 |
| c14_customer_history | 46.8 | 1.0 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 44.1 | 89.1 |
| 8 | PostgreSQL | 1,632.8 | 7.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


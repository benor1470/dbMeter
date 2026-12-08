# Cache-proof comparison: Mixed templates, 1 and 8 clients

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 643.2 | 11.8 | 194.2 | 159.5 | **3.31×** | 7.1 · 1065.0 · 21.8 · 19.2 |
| 8 | 1,266.9 | 16.4 | 297.9 | 276.9 | **4.25×** | 20.2 · 5308.4 · 107.5 · 66.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 91.2 | 1.1 | 21.5 | 19.7 |
| c02_store_pivot | 90.5 | 1.4 | 20.8 | 19.3 |
| c03_margin_top | 88.5 | 1.3 | 21.4 | 19.3 |
| c04_having_band | 89.1 | 1.0 | 21.1 | 19.9 |
| c05_nested_in | 91.2 | 1.1 | 21.5 | 20.1 |
| c06_churn_not_in | 90.7 | 1.1 | 20.9 | 19.0 |
| c07_before_after | 89.7 | 1.2 | 21.9 | 19.6 |
| c08_scalar_share | 89.5 | 1.1 | 21.0 | 19.5 |
| c09_union_all | 91.0 | 1.3 | 21.4 | 19.5 |
| c10_day_region_grid | 90.6 | 1.1 | 21.5 | 19.8 |
| c11_star_month | 89.8 | 1.2 | 20.8 | 19.8 |
| c12_distinct | 90.5 | 1.2 | 21.5 | 20.2 |
| c13_id_range | 91.0 | 1.0 | 21.3 | 19.8 |
| c14_customer_history | 88.7 | 1.2 | 21.8 | 19.4 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 12.8 | 1163.3 |
| IRDB | 45.0 | 170.0 |
| IRDB, no subquery cache | 62.7 | 123.9 |
| RAMSQL | 603.1 | 7.2 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 2, 8 clients: 1 wrong
- RAMSQL trial 1, 8 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c05_nested_in, c06_churn_not_in, c08_scalar_share, c09_union_all, c12_distinct, c13_id_range; rerun with a larger --pool
- RAMSQL trial 2, 8 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c04_having_band, c09_union_all, c10_day_region_grid, c13_id_range, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 3, 8 clients: parameter pool of 8,000 may have wrapped for c05_nested_in; rerun with a larger --pool


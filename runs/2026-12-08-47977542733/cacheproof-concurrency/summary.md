# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,270.1 | 34.2 | 311.8 | 304.8 | **4.07×** | 43.5 · 4096.0 · 219.1 · 145.4 |
| 48 | 1,265.8 | 43.4 | 322.0 | 314.8 | **3.93×** | 65.0 · 3047.4 · 315.4 · 282.6 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.7 | 3.1 | 23.3 | 22.5 |
| c02_store_pivot | 90.5 | 2.9 | 23.1 | 21.8 |
| c03_margin_top | 90.6 | 2.6 | 23.3 | 22.7 |
| c04_having_band | 90.5 | 3.0 | 22.4 | 22.5 |
| c05_nested_in | 90.3 | 3.0 | 23.3 | 23.5 |
| c06_churn_not_in | 90.3 | 3.5 | 22.1 | 21.4 |
| c07_before_after | 89.0 | 3.4 | 22.5 | 23.2 |
| c08_scalar_share | 90.5 | 3.2 | 22.4 | 23.3 |
| c09_union_all | 90.6 | 3.4 | 21.8 | 23.0 |
| c10_day_region_grid | 91.5 | 3.1 | 23.0 | 22.4 |
| c11_star_month | 90.3 | 3.0 | 22.8 | 22.7 |
| c12_distinct | 91.1 | 2.9 | 23.2 | 22.2 |
| c13_id_range | 89.7 | 3.2 | 23.6 | 22.3 |
| c14_customer_history | 92.2 | 2.9 | 22.8 | 22.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- RAMSQL trial 1, 24 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c02_store_pivot, c03_margin_top, c06_churn_not_in, c07_before_after, c13_id_range, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 1, 48 clients: parameter pool of 8,000 may have wrapped for c02_store_pivot, c03_margin_top, c05_nested_in, c07_before_after, c08_scalar_share, c10_day_region_grid, c11_star_month, c12_distinct, c13_id_range, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 2, 24 clients: parameter pool of 8,000 may have wrapped for c03_margin_top, c04_having_band, c05_nested_in, c06_churn_not_in, c08_scalar_share, c11_star_month, c12_distinct, c13_id_range; rerun with a larger --pool
- RAMSQL trial 2, 48 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c10_day_region_grid, c12_distinct, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 3, 24 clients: parameter pool of 8,000 may have wrapped for c06_churn_not_in, c10_day_region_grid, c12_distinct, c13_id_range; rerun with a larger --pool
- RAMSQL trial 3, 48 clients: parameter pool of 8,000 may have wrapped for c09_union_all, c14_customer_history; rerun with a larger --pool


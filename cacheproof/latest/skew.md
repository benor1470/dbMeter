# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,394.6 | 18.4 | 278.8 | 296.8 | **5.00×** | 15.0 · 5046.3 · 141.3 · 56.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 99.2 | 1.2 | 19.7 | 21.0 |
| c02_store_pivot | 97.6 | 1.3 | 20.0 | 21.3 |
| c03_margin_top | 98.5 | 1.3 | 19.3 | 21.7 |
| c04_having_band | 99.9 | 1.3 | 19.9 | 21.1 |
| c05_nested_in | 99.3 | 1.2 | 20.0 | 21.1 |
| c06_churn_not_in | 100.4 | 1.4 | 19.9 | 21.6 |
| c07_before_after | 98.9 | 1.4 | 20.7 | 20.6 |
| c08_scalar_share | 99.5 | 1.5 | 19.6 | 22.0 |
| c09_union_all | 99.7 | 1.3 | 19.6 | 20.8 |
| c10_day_region_grid | 99.7 | 1.3 | 19.5 | 20.5 |
| c11_star_month | 101.9 | 1.3 | 18.8 | 20.5 |
| c12_distinct | 98.4 | 1.4 | 19.3 | 21.6 |
| c13_id_range | 99.9 | 1.4 | 20.5 | 20.7 |
| c14_customer_history | 101.1 | 1.3 | 19.3 | 21.4 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- RAMSQL trial 1, 8 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c02_store_pivot, c03_margin_top, c04_having_band, c05_nested_in, c06_churn_not_in, c07_before_after, c08_scalar_share, c09_union_all, c10_day_region_grid, c11_star_month, c12_distinct, c13_id_range, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 2, 8 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c02_store_pivot, c03_margin_top, c04_having_band, c05_nested_in, c06_churn_not_in, c07_before_after, c08_scalar_share, c09_union_all, c10_day_region_grid, c11_star_month, c12_distinct, c13_id_range, c14_customer_history; rerun with a larger --pool
- RAMSQL trial 3, 8 clients: parameter pool of 8,000 may have wrapped for c01_cross_grid, c02_store_pivot, c03_margin_top, c04_having_band, c05_nested_in, c06_churn_not_in, c07_before_after, c08_scalar_share, c09_union_all, c10_day_region_grid, c11_star_month, c12_distinct, c13_id_range, c14_customer_history; rerun with a larger --pool


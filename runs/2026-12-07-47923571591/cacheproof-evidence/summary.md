# Cache-proof comparison: a new, verified answer for every execution

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 1 trial(s) of 3 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5.0 | 9.3 | 34.0 | 0.15× | 726.8 · 1884.2 · 170.0 |
| 8 | 9.3 | 24.7 | 74.0 | 0.13× | 2037.5 · 696.3 · 219.1 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB |
| --- | ---: | ---: | ---: |
| c01_cross_grid | 0.6 | 1.5 | 6.9 |
| c02_store_pivot | 0.8 | 2.1 | 4.6 |
| c03_margin_top | 0.0 | 1.5 | 7.2 |
| c04_having_band | 0.8 | 1.8 | 6.2 |
| c05_nested_in | 0.3 | 1.5 | 4.3 |
| c06_churn_not_in | 0.3 | 1.5 | 5.2 |
| c07_before_after | 1.4 | 2.1 | 6.5 |
| c08_scalar_share | 1.4 | 0.9 | 4.9 |
| c09_union_all | 0.8 | 1.5 | 4.6 |
| c10_day_region_grid | 0.8 | 2.4 | 4.9 |
| c11_star_month | 0.3 | 1.5 | 3.9 |
| c12_distinct | 0.6 | 1.8 | 5.2 |
| c13_id_range | 0.6 | 2.1 | 4.6 |
| c14_customer_history | 0.6 | 2.1 | 4.9 |

Ratios are against the faster of PostgreSQL and IRDB; bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


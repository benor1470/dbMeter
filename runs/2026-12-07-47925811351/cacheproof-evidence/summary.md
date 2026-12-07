# Cache-proof comparison: a new, verified answer for every execution

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 1 trial(s) of 3 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5.6 | 16.9 | 56.1 | 0.10× | 707.2 · 1097.7 · 99.3 |
| 8 | 11.7 | 44.2 | 108.3 | 0.11× | 2244.1 · 520.2 · 145.4 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB |
| --- | ---: | ---: | ---: |
| c01_cross_grid | 1.0 | 1.9 | 7.9 |
| c02_store_pivot | 0.7 | 3.8 | 5.3 |
| c03_margin_top | 0.5 | 4.1 | 7.6 |
| c04_having_band | 1.0 | 2.5 | 5.9 |
| c05_nested_in | 0.0 | 2.5 | 10.5 |
| c06_churn_not_in | 0.7 | 3.2 | 7.9 |
| c07_before_after | 1.0 | 2.5 | 7.6 |
| c08_scalar_share | 0.7 | 3.8 | 7.6 |
| c09_union_all | 1.4 | 1.6 | 6.6 |
| c10_day_region_grid | 0.7 | 4.1 | 7.6 |
| c11_star_month | 1.7 | 1.9 | 6.6 |
| c12_distinct | 1.0 | 4.1 | 8.6 |
| c13_id_range | 1.2 | 4.1 | 10.5 |
| c14_customer_history | 0.2 | 3.8 | 8.2 |

Ratios are against the faster of PostgreSQL and IRDB; bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 8,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 981.3 | 30.3 | 302.1 | 303.8 | **3.25×** | 62.0 · 2326.5 · 299.0 · 145.4 |
| 48 | 977.9 | 33.7 | 308.7 | 311.2 | **3.17×** | 89.1 · 3964.9 · 389.1 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 70.9 | 2.4 | 21.9 | 22.1 |
| c02_store_pivot | 70.0 | 2.5 | 21.8 | 21.9 |
| c03_margin_top | 71.0 | 2.5 | 21.5 | 22.5 |
| c04_having_band | 70.8 | 2.7 | 22.7 | 22.0 |
| c05_nested_in | 69.6 | 2.4 | 22.4 | 21.4 |
| c06_churn_not_in | 69.8 | 2.3 | 22.4 | 22.0 |
| c07_before_after | 70.3 | 2.5 | 21.7 | 22.6 |
| c08_scalar_share | 70.0 | 2.3 | 21.2 | 22.0 |
| c09_union_all | 68.8 | 2.3 | 22.0 | 22.6 |
| c10_day_region_grid | 69.5 | 2.5 | 21.8 | 22.0 |
| c11_star_month | 69.9 | 2.3 | 22.3 | 22.1 |
| c12_distinct | 69.2 | 2.4 | 22.0 | 21.9 |
| c13_id_range | 69.7 | 2.3 | 21.2 | 22.3 |
| c14_customer_history | 69.1 | 2.5 | 21.4 | 21.7 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


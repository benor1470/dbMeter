# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,248.1 | 36.3 | 308.5 | 323.8 | **4.05×** | 40.4 · 3375.1 · 223.2 · 137.2 |
| 48 | 1,240.0 | 44.3 | 322.2 | 333.4 | **3.85×** | 74.8 · 2785.3 · 315.4 · 256.0 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 88.6 | 3.0 | 23.4 | 23.4 |
| c02_store_pivot | 88.6 | 3.0 | 23.0 | 24.2 |
| c03_margin_top | 88.8 | 3.0 | 23.1 | 24.3 |
| c04_having_band | 88.0 | 3.0 | 23.1 | 24.2 |
| c05_nested_in | 88.5 | 3.1 | 23.1 | 24.3 |
| c06_churn_not_in | 89.3 | 3.2 | 22.0 | 23.0 |
| c07_before_after | 88.7 | 3.1 | 24.0 | 23.9 |
| c08_scalar_share | 89.6 | 3.1 | 23.3 | 24.3 |
| c09_union_all | 88.4 | 3.3 | 23.2 | 24.1 |
| c10_day_region_grid | 89.5 | 2.9 | 23.0 | 23.7 |
| c11_star_month | 88.0 | 3.2 | 22.9 | 23.6 |
| c12_distinct | 88.6 | 3.2 | 23.5 | 23.1 |
| c13_id_range | 90.3 | 3.2 | 23.2 | 23.7 |
| c14_customer_history | 89.2 | 3.2 | 22.4 | 23.8 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


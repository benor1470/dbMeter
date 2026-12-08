# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 622.7 | 13.6 | 191.1 | 166.1 | **3.26×** | 7.4 · 974.8 · 23.3 · 18.7 |
| 8 | 1,241.0 | 16.7 | 295.5 | 280.2 | **4.20×** | 20.7 · 5308.4 · 107.5 · 63.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | 89.5 | 1.1 | 20.8 | 19.8 |
| c02_store_pivot | 90.6 | 1.3 | 20.9 | 19.5 |
| c03_margin_top | 88.7 | 1.1 | 21.2 | 19.6 |
| c04_having_band | 88.6 | 1.4 | 21.3 | 19.9 |
| c05_nested_in | 88.0 | 1.1 | 21.0 | 20.0 |
| c06_churn_not_in | 87.4 | 1.2 | 20.8 | 20.2 |
| c07_before_after | 89.5 | 1.4 | 20.8 | 19.7 |
| c08_scalar_share | 88.0 | 1.3 | 21.3 | 20.2 |
| c09_union_all | 89.2 | 1.2 | 21.8 | 20.7 |
| c10_day_region_grid | 88.7 | 1.1 | 20.6 | 20.2 |
| c11_star_month | 87.6 | 1.1 | 21.3 | 20.5 |
| c12_distinct | 88.0 | 1.2 | 21.7 | 20.5 |
| c13_id_range | 88.7 | 1.2 | 20.7 | 20.5 |
| c14_customer_history | 88.7 | 1.1 | 21.2 | 19.7 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 14.8 | 1065.0 |
| IRDB | 54.8 | 149.5 |
| IRDB, no subquery cache | 62.9 | 133.1 |
| RAMSQL | 589.4 | 7.9 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


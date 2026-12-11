# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 973.7 | 69.8 | 292.8 | 86.3 | 298.6 | 300.4 | **3.26×** | 57.9 · 1359.9 · 165.9 · 512.0 · 282.6 · 149.5 |
| 48 | 964.1 | 71.4 | 297.3 | 85.0 | 308.0 | 302.0 | **3.13×** | 85.0 · 2523.1 · 364.5 · 1007.6 · 389.1 · 290.8 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 69.4 | 5.1 | 21.1 | 6.0 | 22.5 | 21.6 |
| c02_store_pivot | 69.2 | 5.1 | 21.6 | 6.1 | 21.4 | 22.5 |
| c03_margin_top | 69.9 | 4.8 | 21.2 | 6.8 | 21.6 | 21.3 |
| c04_having_band | 68.6 | 5.1 | 21.2 | 6.0 | 22.0 | 21.2 |
| c05_nested_in | 68.7 | 5.0 | 21.4 | 6.0 | 22.1 | 21.9 |
| c06_churn_not_in | 70.3 | 5.3 | 20.1 | 6.1 | 22.0 | 21.1 |
| c07_before_after | 69.0 | 4.9 | 21.6 | 6.2 | 21.4 | 21.9 |
| c08_scalar_share | 70.9 | 5.0 | 21.2 | 5.8 | 21.8 | 20.9 |
| c09_union_all | 69.3 | 5.2 | 21.6 | 5.9 | 22.2 | 20.6 |
| c10_day_region_grid | 68.1 | 4.9 | 20.9 | 5.9 | 21.8 | 21.5 |
| c11_star_month | 69.1 | 5.2 | 21.2 | 6.1 | 21.8 | 21.5 |
| c12_distinct | 68.5 | 5.3 | 21.3 | 6.0 | 22.3 | 22.0 |
| c13_id_range | 66.8 | 5.1 | 20.6 | 6.0 | 21.3 | 21.6 |
| c14_customer_history | 69.7 | 5.0 | 21.6 | 5.8 | 21.7 | 21.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.3 | 12.5 | - | 0.4 | - |
| IRDB, no subquery cache | 0.4 | 1.0 | - | 0.4 | - |
| DuckDB | -0.1 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.2 | - | 1.0 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


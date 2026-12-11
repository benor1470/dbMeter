# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,274.8 | 110.2 | 351.6 | 109.4 | 314.8 | 319.8 | **3.63×** | 44.5 · 811.0 · 145.4 · 397.3 · 210.9 · 137.2 |
| 48 | 1,270.4 | 113.6 | 351.0 | 103.4 | 324.2 | 330.6 | **3.62×** | 64.0 · 1556.5 · 331.8 · 843.8 · 323.6 · 260.1 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.6 | 7.8 | 25.2 | 7.6 | 23.5 | 23.3 |
| c02_store_pivot | 91.2 | 7.9 | 25.2 | 7.7 | 22.9 | 23.2 |
| c03_margin_top | 90.6 | 8.0 | 24.7 | 7.5 | 23.1 | 23.9 |
| c04_having_band | 91.9 | 8.0 | 25.3 | 7.3 | 24.0 | 23.5 |
| c05_nested_in | 92.2 | 8.3 | 24.4 | 7.4 | 23.1 | 23.7 |
| c06_churn_not_in | 90.1 | 8.5 | 25.7 | 7.4 | 23.6 | 24.2 |
| c07_before_after | 90.9 | 8.4 | 24.4 | 7.4 | 23.8 | 23.4 |
| c08_scalar_share | 91.4 | 7.7 | 24.8 | 7.8 | 22.7 | 23.2 |
| c09_union_all | 90.1 | 8.1 | 25.2 | 7.5 | 22.8 | 23.5 |
| c10_day_region_grid | 90.4 | 8.2 | 25.6 | 7.4 | 23.1 | 23.4 |
| c11_star_month | 90.5 | 8.0 | 24.6 | 7.8 | 23.5 | 24.3 |
| c12_distinct | 90.0 | 8.1 | 24.7 | 7.1 | 22.5 | 23.6 |
| c13_id_range | 92.0 | 8.0 | 25.3 | 7.4 | 23.1 | 23.5 |
| c14_customer_history | 90.0 | 8.0 | 24.5 | 7.4 | 22.8 | 23.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 13.0 | - | 0.4 | - |
| IRDB, no subquery cache | -0.3 | 0.3 | - | 0.4 | - |
| DuckDB | 0.1 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.5 | 2.6 | - | 1.2 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


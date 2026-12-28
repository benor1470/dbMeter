# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,103.3 | 68.2 | 295.6 | 88.5 | 275.1 | 303.1 | **3.73×** | 64.0 · 1327.1 · 161.8 · 495.6 · 299.0 · 149.5 |
| 48 | 1,109.3 | 69.2 | 297.9 | 87.8 | 292.1 | 303.8 | **3.72×** | 111.6 · 2523.1 · 372.7 · 991.2 · 389.1 · 282.6 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 78.1 | 5.0 | 20.9 | 6.2 | 21.3 | 21.5 |
| c02_store_pivot | 79.0 | 5.1 | 21.0 | 6.5 | 21.3 | 21.6 |
| c03_margin_top | 79.5 | 5.0 | 21.8 | 6.2 | 21.3 | 22.4 |
| c04_having_band | 79.2 | 5.0 | 21.8 | 6.3 | 21.1 | 21.6 |
| c05_nested_in | 78.7 | 4.6 | 21.3 | 6.5 | 21.0 | 21.6 |
| c06_churn_not_in | 78.7 | 4.9 | 20.4 | 5.8 | 21.3 | 22.3 |
| c07_before_after | 79.2 | 5.1 | 21.3 | 6.0 | 21.6 | 21.9 |
| c08_scalar_share | 80.4 | 5.1 | 21.3 | 6.2 | 20.1 | 21.7 |
| c09_union_all | 78.9 | 5.1 | 21.9 | 6.6 | 21.5 | 21.5 |
| c10_day_region_grid | 79.7 | 5.0 | 21.9 | 6.5 | 20.7 | 21.5 |
| c11_star_month | 80.3 | 4.8 | 21.9 | 6.2 | 20.7 | 21.6 |
| c12_distinct | 80.7 | 5.1 | 21.4 | 6.4 | 21.0 | 21.2 |
| c13_id_range | 79.9 | 5.0 | 21.3 | 6.1 | 21.2 | 21.8 |
| c14_customer_history | 79.6 | 5.0 | 21.5 | 6.5 | 21.9 | 21.5 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 12.4 | - | 0.4 | - |
| IRDB, no subquery cache | 0.5 | 1.2 | - | 0.4 | - |
| DuckDB | -0.1 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.2 | - | 0.9 | - |
| RAMSQL | 0.4 | 0.8 | 0.5 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


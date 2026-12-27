# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 272.7 | 24.1 | 124.1 | 54.1 | 152.5 | 164.9 | 1.79× | 70.7 · 1261.6 · 137.2 · 307.2 · 130.0 · 103.4 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 18.6 | 1.7 | 8.6 | 3.8 | 10.8 | 11.3 |
| c02_store_pivot | 20.2 | 1.7 | 8.6 | 3.7 | 10.9 | 11.8 |
| c03_margin_top | 19.3 | 1.7 | 9.1 | 4.2 | 10.8 | 12.0 |
| c04_having_band | 20.1 | 1.7 | 9.3 | 4.0 | 10.9 | 11.5 |
| c05_nested_in | 20.4 | 1.8 | 9.0 | 3.8 | 10.9 | 11.5 |
| c06_churn_not_in | 19.9 | 1.7 | 8.9 | 3.7 | 10.8 | 11.6 |
| c07_before_after | 19.5 | 1.7 | 8.5 | 3.9 | 10.9 | 11.9 |
| c08_scalar_share | 19.9 | 1.6 | 8.6 | 3.7 | 11.6 | 12.3 |
| c09_union_all | 19.7 | 1.7 | 9.1 | 3.9 | 10.8 | 11.7 |
| c10_day_region_grid | 19.8 | 1.8 | 8.6 | 3.7 | 10.8 | 12.0 |
| c11_star_month | 19.5 | 1.6 | 9.0 | 3.6 | 10.8 | 11.8 |
| c12_distinct | 20.2 | 1.6 | 9.2 | 3.9 | 11.0 | 11.6 |
| c13_id_range | 19.8 | 1.6 | 9.0 | 4.1 | 10.7 | 11.6 |
| c14_customer_history | 19.7 | 1.8 | 8.8 | 3.9 | 11.1 | 12.0 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 1.0 | - | 0.1 | - |
| IRDB | 0.6 | 2.9 | - | 0.2 | - |
| IRDB, no subquery cache | 0.7 | 0.8 | - | 0.2 | - |
| DuckDB | 0.4 | 0.4 | - | 0.4 | 0.1 |
| ClickHouse | 0.7 | 1.1 | - | 0.6 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


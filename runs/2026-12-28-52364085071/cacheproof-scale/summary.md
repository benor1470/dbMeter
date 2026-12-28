# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 375.2 | 21.4 | 113.7 | 49.0 | 135.5 | 150.9 | **2.77×** | 59.9 · 1425.4 · 157.7 · 340.0 · 137.2 · 111.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 26.8 | 1.5 | 8.0 | 3.1 | 9.8 | 10.8 |
| c02_store_pivot | 26.8 | 1.5 | 7.9 | 3.5 | 9.7 | 10.4 |
| c03_margin_top | 25.8 | 1.7 | 7.8 | 3.7 | 9.1 | 10.6 |
| c04_having_band | 26.7 | 1.6 | 8.0 | 3.5 | 9.5 | 10.4 |
| c05_nested_in | 26.3 | 1.5 | 8.1 | 3.4 | 10.6 | 11.6 |
| c06_churn_not_in | 26.8 | 1.5 | 8.2 | 3.3 | 9.5 | 10.7 |
| c07_before_after | 27.2 | 1.6 | 8.0 | 3.5 | 9.6 | 10.3 |
| c08_scalar_share | 26.8 | 1.5 | 8.3 | 3.5 | 9.8 | 10.7 |
| c09_union_all | 26.0 | 1.5 | 8.2 | 3.6 | 10.4 | 10.6 |
| c10_day_region_grid | 26.4 | 1.6 | 8.1 | 3.5 | 10.1 | 10.5 |
| c11_star_month | 26.8 | 1.4 | 8.2 | 3.3 | 9.7 | 10.6 |
| c12_distinct | 26.0 | 1.6 | 8.0 | 3.4 | 9.8 | 10.5 |
| c13_id_range | 26.9 | 1.7 | 8.4 | 3.7 | 9.5 | 11.3 |
| c14_customer_history | 26.5 | 1.3 | 8.0 | 3.5 | 9.8 | 10.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 1.0 | - | 0.1 | - |
| IRDB | 0.7 | 2.9 | - | 0.2 | - |
| IRDB, no subquery cache | 0.9 | 0.9 | - | 0.2 | - |
| DuckDB | 0.4 | 0.4 | - | 0.4 | 0.1 |
| ClickHouse | 0.5 | 1.1 | - | 0.6 | - |
| RAMSQL | 0.9 | 1.2 | 1.0 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


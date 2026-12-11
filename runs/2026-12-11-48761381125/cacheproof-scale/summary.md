# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 316.9 | 24.8 | 105.5 | 40.9 | 123.1 | 131.7 | **2.57×** | 66.6 · 1163.3 · 170.0 · 372.7 · 145.4 · 121.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 22.9 | 1.5 | 7.5 | 2.9 | 8.3 | 9.4 |
| c02_store_pivot | 22.3 | 1.8 | 7.4 | 3.0 | 8.8 | 9.3 |
| c03_margin_top | 22.5 | 1.9 | 7.5 | 2.7 | 8.5 | 9.5 |
| c04_having_band | 22.1 | 1.7 | 7.7 | 3.0 | 9.0 | 9.2 |
| c05_nested_in | 22.6 | 1.8 | 7.7 | 2.9 | 8.8 | 9.4 |
| c06_churn_not_in | 23.0 | 1.8 | 7.4 | 3.0 | 9.0 | 9.4 |
| c07_before_after | 22.6 | 1.9 | 7.4 | 3.1 | 8.7 | 9.0 |
| c08_scalar_share | 22.8 | 1.6 | 7.6 | 2.8 | 8.4 | 9.7 |
| c09_union_all | 23.2 | 1.9 | 7.7 | 2.9 | 8.4 | 9.6 |
| c10_day_region_grid | 22.3 | 1.7 | 7.6 | 2.9 | 8.2 | 9.1 |
| c11_star_month | 22.3 | 1.7 | 7.5 | 2.9 | 8.4 | 9.9 |
| c12_distinct | 22.5 | 1.9 | 7.4 | 2.9 | 9.0 | 8.6 |
| c13_id_range | 22.7 | 1.7 | 7.7 | 3.0 | 9.3 | 9.2 |
| c14_customer_history | 22.9 | 1.6 | 7.4 | 2.9 | 8.5 | 9.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.9 | 1.0 | - | 0.1 | - |
| IRDB | 0.6 | 2.2 | - | 0.2 | - |
| IRDB, no subquery cache | 0.9 | 0.9 | - | 0.2 | - |
| DuckDB | 0.3 | 0.3 | - | 0.4 | 0.1 |
| ClickHouse | 0.6 | 1.1 | - | 0.5 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 355.9 | 28.0 | 111.2 | 43.1 | 128.3 | 140.6 | **2.77×** | 63.0 · 1130.5 · 157.7 · 340.0 · 145.4 · 117.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 24.7 | 2.1 | 8.2 | 3.2 | 9.4 | 10.1 |
| c02_store_pivot | 24.3 | 2.0 | 8.1 | 3.0 | 9.2 | 9.6 |
| c03_margin_top | 24.9 | 1.9 | 7.6 | 3.0 | 9.3 | 9.6 |
| c04_having_band | 25.3 | 1.9 | 8.0 | 3.3 | 9.4 | 10.0 |
| c05_nested_in | 25.9 | 2.0 | 7.8 | 2.9 | 8.8 | 10.0 |
| c06_churn_not_in | 24.9 | 1.9 | 8.2 | 2.8 | 8.6 | 9.9 |
| c07_before_after | 25.8 | 2.0 | 7.7 | 3.2 | 9.0 | 9.7 |
| c08_scalar_share | 26.5 | 1.9 | 8.5 | 3.0 | 9.5 | 10.0 |
| c09_union_all | 25.3 | 1.9 | 7.9 | 3.0 | 8.6 | 10.2 |
| c10_day_region_grid | 25.0 | 2.2 | 7.9 | 2.9 | 9.0 | 10.0 |
| c11_star_month | 24.7 | 2.2 | 7.8 | 2.8 | 8.9 | 9.6 |
| c12_distinct | 25.1 | 2.0 | 7.9 | 2.9 | 9.2 | 9.5 |
| c13_id_range | 26.2 | 2.0 | 7.5 | 3.1 | 9.1 | 9.7 |
| c14_customer_history | 25.3 | 2.1 | 7.3 | 3.1 | 9.5 | 9.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.8 | 1.0 | - | 0.1 | - |
| IRDB | 0.7 | 2.5 | - | 0.2 | - |
| IRDB, no subquery cache | 0.7 | 0.7 | - | 0.2 | - |
| DuckDB | 0.3 | 0.3 | - | 0.4 | 0.1 |
| ClickHouse | 0.6 | 1.1 | - | 0.5 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


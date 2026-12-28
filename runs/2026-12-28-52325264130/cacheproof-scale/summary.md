# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 313.9 | 19.5 | 94.9 | 35.1 | 120.4 | 128.7 | **2.61×** | 66.6 · 1589.2 · 186.4 · 438.3 · 149.5 · 128.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 22.6 | 1.5 | 6.5 | 2.6 | 9.2 | 9.0 |
| c02_store_pivot | 23.0 | 1.4 | 6.6 | 2.5 | 8.4 | 8.7 |
| c03_margin_top | 22.7 | 1.3 | 6.5 | 2.4 | 8.3 | 8.7 |
| c04_having_band | 22.3 | 1.2 | 6.8 | 2.6 | 8.4 | 8.9 |
| c05_nested_in | 22.4 | 1.4 | 7.2 | 2.5 | 8.5 | 9.5 |
| c06_churn_not_in | 22.4 | 1.5 | 6.8 | 2.4 | 8.5 | 9.1 |
| c07_before_after | 22.1 | 1.3 | 7.0 | 2.5 | 8.7 | 9.1 |
| c08_scalar_share | 22.8 | 1.5 | 6.9 | 2.5 | 9.0 | 9.1 |
| c09_union_all | 21.7 | 1.6 | 7.1 | 2.6 | 8.2 | 9.4 |
| c10_day_region_grid | 22.3 | 1.4 | 6.9 | 2.4 | 8.0 | 9.1 |
| c11_star_month | 22.4 | 1.2 | 7.3 | 2.3 | 8.2 | 8.5 |
| c12_distinct | 23.0 | 1.4 | 6.4 | 2.5 | 8.6 | 8.8 |
| c13_id_range | 22.1 | 1.4 | 6.8 | 2.6 | 9.0 | 8.9 |
| c14_customer_history | 22.0 | 1.4 | 6.7 | 2.4 | 8.2 | 9.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| IRDB | 0.8 | 2.4 | - | 0.2 | - |
| IRDB, no subquery cache | 0.5 | 0.6 | - | 0.2 | - |
| DuckDB | 0.3 | 0.3 | - | 0.4 | 0.1 |
| ClickHouse | 0.7 | 1.0 | - | 0.5 | - |
| RAMSQL | 0.8 | 1.1 | 1.0 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 263.7 | 20.5 | 95.9 | 34.7 | 119.8 | 128.9 | **2.20×** | 91.1 · 1589.2 · 182.3 · 479.2 · 149.5 · 126.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 19.8 | 1.5 | 6.8 | 2.4 | 8.5 | 8.7 |
| c02_store_pivot | 18.8 | 1.2 | 6.7 | 2.6 | 8.6 | 8.9 |
| c03_margin_top | 19.2 | 1.4 | 6.5 | 2.9 | 9.0 | 9.2 |
| c04_having_band | 18.6 | 1.5 | 7.1 | 2.4 | 8.3 | 9.4 |
| c05_nested_in | 19.0 | 1.4 | 6.8 | 2.6 | 8.2 | 8.9 |
| c06_churn_not_in | 18.8 | 1.5 | 6.4 | 2.4 | 8.8 | 9.3 |
| c07_before_after | 18.1 | 1.6 | 7.1 | 2.4 | 8.2 | 9.2 |
| c08_scalar_share | 19.0 | 1.5 | 6.9 | 2.5 | 8.3 | 9.4 |
| c09_union_all | 19.3 | 1.5 | 7.0 | 2.5 | 8.4 | 8.6 |
| c10_day_region_grid | 18.0 | 1.2 | 7.2 | 2.4 | 8.4 | 8.7 |
| c11_star_month | 17.8 | 1.3 | 7.1 | 2.5 | 8.1 | 9.2 |
| c12_distinct | 19.7 | 1.6 | 6.9 | 2.3 | 8.0 | 9.3 |
| c13_id_range | 19.0 | 1.5 | 6.5 | 2.5 | 8.7 | 9.4 |
| c14_customer_history | 19.6 | 1.5 | 7.0 | 2.5 | 8.6 | 9.0 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| IRDB | 0.6 | 2.4 | - | 0.2 | - |
| IRDB, no subquery cache | 0.5 | 0.6 | - | 0.2 | - |
| DuckDB | 0.2 | 0.3 | - | 0.3 | 0.1 |
| ClickHouse | 0.6 | 1.0 | - | 0.5 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


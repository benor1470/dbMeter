# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 266.1 | 19.2 | 93.0 | 35.2 | 120.0 | 127.8 | **2.22×** | 80.9 · 1654.8 · 190.5 · 430.1 · 153.6 · 130.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 19.3 | 1.4 | 6.5 | 2.3 | 8.5 | 9.3 |
| c02_store_pivot | 18.7 | 1.3 | 6.6 | 2.6 | 8.6 | 9.2 |
| c03_margin_top | 18.9 | 1.5 | 6.7 | 2.6 | 8.2 | 8.4 |
| c04_having_band | 18.5 | 1.4 | 7.3 | 2.6 | 8.7 | 9.4 |
| c05_nested_in | 19.6 | 1.5 | 6.4 | 2.5 | 8.4 | 9.2 |
| c06_churn_not_in | 19.1 | 1.3 | 7.2 | 2.4 | 8.4 | 9.5 |
| c07_before_after | 18.8 | 1.4 | 6.4 | 2.6 | 7.9 | 8.5 |
| c08_scalar_share | 19.0 | 1.6 | 7.2 | 2.4 | 8.3 | 8.9 |
| c09_union_all | 19.5 | 1.5 | 6.9 | 2.2 | 8.4 | 9.1 |
| c10_day_region_grid | 18.7 | 1.3 | 6.7 | 2.4 | 8.6 | 8.7 |
| c11_star_month | 18.8 | 1.3 | 6.5 | 2.5 | 8.9 | 9.6 |
| c12_distinct | 19.5 | 1.2 | 6.6 | 2.4 | 8.4 | 9.2 |
| c13_id_range | 18.8 | 1.2 | 6.6 | 2.4 | 9.1 | 8.9 |
| c14_customer_history | 18.8 | 1.3 | 7.0 | 2.8 | 8.3 | 8.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| IRDB | 0.7 | 2.5 | - | 0.2 | - |
| IRDB, no subquery cache | 0.7 | 0.8 | - | 0.2 | - |
| DuckDB | 0.4 | 0.4 | - | 0.4 | 0.1 |
| ClickHouse | 0.6 | 1.0 | - | 0.5 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


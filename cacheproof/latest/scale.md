# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 296.2 | 22.6 | 119.3 | 51.2 | 150.7 | 159.9 | 1.97× | 78.8 · 1359.9 · 149.5 · 315.4 · 133.1 · 105.5 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 21.6 | 1.7 | 8.3 | 3.5 | 10.9 | 12.0 |
| c02_store_pivot | 21.3 | 1.5 | 8.7 | 3.7 | 10.3 | 11.9 |
| c03_margin_top | 21.4 | 1.7 | 8.9 | 3.8 | 10.9 | 11.2 |
| c04_having_band | 20.8 | 1.8 | 8.6 | 3.3 | 10.7 | 11.4 |
| c05_nested_in | 21.0 | 1.7 | 8.1 | 3.7 | 10.8 | 10.9 |
| c06_churn_not_in | 21.5 | 1.5 | 8.8 | 3.4 | 10.8 | 11.6 |
| c07_before_after | 21.4 | 1.6 | 8.5 | 3.6 | 10.1 | 11.2 |
| c08_scalar_share | 20.6 | 1.6 | 8.7 | 3.7 | 10.8 | 11.0 |
| c09_union_all | 21.1 | 1.6 | 8.4 | 3.5 | 10.6 | 10.6 |
| c10_day_region_grid | 21.5 | 1.4 | 8.2 | 3.5 | 10.1 | 10.9 |
| c11_star_month | 20.8 | 1.8 | 8.9 | 3.5 | 10.7 | 11.6 |
| c12_distinct | 22.4 | 1.6 | 8.7 | 3.6 | 10.7 | 10.9 |
| c13_id_range | 20.9 | 1.5 | 8.4 | 3.9 | 10.8 | 11.3 |
| c14_customer_history | 19.9 | 1.6 | 8.4 | 3.2 | 11.0 | 11.3 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| IRDB | 0.7 | 3.0 | - | 0.2 | - |
| IRDB, no subquery cache | 0.7 | 0.7 | - | 0.2 | - |
| DuckDB | 0.4 | 0.4 | - | 0.4 | 0.1 |
| ClickHouse | 0.6 | 1.1 | - | 0.5 | - |
| RAMSQL | 1.7 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


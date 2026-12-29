# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 273.1 | 21.2 | 79.9 | 31.1 | 99.0 | 108.1 | **2.76×** | 70.7 · 1458.2 · 223.2 · 462.8 · 178.2 · 161.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 20.7 | 1.4 | 5.9 | 2.2 | 6.7 | 7.3 |
| c02_store_pivot | 19.7 | 1.7 | 6.0 | 2.2 | 6.9 | 7.9 |
| c03_margin_top | 19.8 | 1.6 | 5.9 | 2.1 | 6.9 | 7.6 |
| c04_having_band | 19.9 | 1.5 | 5.7 | 1.9 | 7.0 | 7.6 |
| c05_nested_in | 19.2 | 1.7 | 5.8 | 2.1 | 7.4 | 7.9 |
| c06_churn_not_in | 19.9 | 1.5 | 5.6 | 2.4 | 6.8 | 7.7 |
| c07_before_after | 19.2 | 1.3 | 5.5 | 2.2 | 7.3 | 8.0 |
| c08_scalar_share | 20.7 | 1.5 | 5.9 | 2.1 | 6.9 | 7.6 |
| c09_union_all | 19.2 | 1.5 | 5.7 | 2.1 | 7.0 | 7.4 |
| c10_day_region_grid | 20.0 | 1.3 | 5.8 | 2.2 | 7.3 | 7.5 |
| c11_star_month | 19.5 | 1.5 | 5.8 | 2.6 | 6.7 | 7.3 |
| c12_distinct | 19.6 | 1.4 | 5.9 | 2.0 | 6.7 | 7.4 |
| c13_id_range | 19.7 | 1.5 | 5.4 | 2.1 | 7.0 | 7.2 |
| c14_customer_history | 19.4 | 1.6 | 5.6 | 2.3 | 6.6 | 7.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.6 | 0.9 | - | 0.1 | - |
| IRDB | 0.9 | 2.1 | - | 0.2 | - |
| IRDB, no subquery cache | 0.6 | 0.6 | - | 0.2 | - |
| DuckDB | 0.3 | 0.3 | - | 0.3 | 0.1 |
| ClickHouse | 0.6 | 0.9 | - | 0.4 | - |
| RAMSQL | 0.9 | 1.1 | 1.0 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


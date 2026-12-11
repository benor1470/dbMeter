# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 607.9 | 48.1 | 213.7 | 74.7 | 196.2 | 165.9 | **2.84×** | 6.7 · 55.8 · 7.1 · 23.3 · 25.3 · 18.7 |
| 8 | 1,198.3 | 99.8 | 339.5 | 112.9 | 301.0 | 279.8 | **3.53×** | 19.2 · 290.8 · 46.6 · 133.1 · 103.4 · 64.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 84.7 | 7.2 | 24.1 | 8.0 | 21.4 | 20.4 |
| c02_store_pivot | 85.3 | 7.0 | 24.2 | 8.1 | 21.3 | 21.3 |
| c03_margin_top | 85.8 | 7.3 | 24.7 | 8.0 | 22.5 | 20.4 |
| c04_having_band | 85.0 | 7.2 | 24.3 | 7.8 | 21.7 | 20.2 |
| c05_nested_in | 86.7 | 6.8 | 24.3 | 8.0 | 20.9 | 20.1 |
| c06_churn_not_in | 86.3 | 7.2 | 23.3 | 8.1 | 21.5 | 19.2 |
| c07_before_after | 86.0 | 6.5 | 24.1 | 8.0 | 21.6 | 20.3 |
| c08_scalar_share | 84.8 | 6.7 | 24.5 | 7.8 | 21.2 | 20.7 |
| c09_union_all | 84.9 | 6.9 | 24.2 | 8.0 | 21.9 | 19.6 |
| c10_day_region_grid | 84.0 | 7.1 | 23.9 | 7.6 | 21.9 | 20.6 |
| c11_star_month | 87.6 | 7.2 | 23.9 | 7.9 | 21.4 | 19.5 |
| c12_distinct | 84.0 | 7.4 | 24.5 | 8.1 | 21.2 | 19.7 |
| c13_id_range | 85.9 | 7.3 | 23.3 | 8.4 | 21.6 | 20.1 |
| c14_customer_history | 86.6 | 7.4 | 23.9 | 7.9 | 21.2 | 20.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 46.7 | 54.8 |
| IRDB | 64.2 | 123.9 |
| IRDB, no subquery cache | 63.6 | 128.0 |
| DuckDB | 208.5 | 7.1 |
| ClickHouse | 61.1 | 32.5 |
| RAMSQL | 575.0 | 7.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 9.0 | - | 0.3 | - |
| IRDB, no subquery cache | 0.1 | 0.2 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.9 | - | 1.2 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


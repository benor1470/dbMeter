# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 602.8 | 48.4 | 211.4 | 74.8 | 198.0 | 164.3 | **2.85×** | 7.0 · 55.8 · 7.1 · 23.8 · 21.2 · 18.7 |
| 8 | 1,260.7 | 102.4 | 337.9 | 110.9 | 304.1 | 279.4 | **3.73×** | 17.2 · 282.6 · 47.6 · 137.2 · 105.5 · 65.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 89.4 | 7.3 | 24.2 | 7.9 | 21.3 | 19.5 |
| c02_store_pivot | 91.1 | 7.6 | 23.4 | 7.6 | 22.5 | 19.8 |
| c03_margin_top | 88.7 | 7.2 | 24.5 | 7.9 | 21.2 | 20.0 |
| c04_having_band | 89.2 | 7.6 | 23.2 | 7.9 | 21.7 | 19.7 |
| c05_nested_in | 90.6 | 7.3 | 23.8 | 7.9 | 22.2 | 19.5 |
| c06_churn_not_in | 90.5 | 7.2 | 24.8 | 7.8 | 21.8 | 19.6 |
| c07_before_after | 93.1 | 7.5 | 23.9 | 8.3 | 21.5 | 19.3 |
| c08_scalar_share | 90.2 | 7.1 | 23.6 | 8.0 | 21.0 | 19.8 |
| c09_union_all | 90.5 | 7.4 | 24.2 | 7.9 | 21.3 | 19.8 |
| c10_day_region_grid | 91.8 | 7.3 | 24.0 | 7.9 | 21.3 | 20.2 |
| c11_star_month | 89.3 | 7.1 | 24.5 | 7.8 | 21.1 | 20.2 |
| c12_distinct | 88.8 | 7.0 | 24.2 | 8.3 | 21.0 | 20.5 |
| c13_id_range | 88.8 | 7.3 | 24.5 | 7.4 | 21.9 | 19.7 |
| c14_customer_history | 89.7 | 7.7 | 23.9 | 7.9 | 21.9 | 19.9 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 46.5 | 53.8 |
| IRDB | 59.9 | 157.7 |
| IRDB, no subquery cache | 63.4 | 145.4 |
| DuckDB | 206.8 | 7.2 |
| ClickHouse | 58.1 | 35.3 |
| RAMSQL | 545.8 | 8.0 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 8.5 | - | 0.3 | - |
| IRDB, no subquery cache | -0.1 | -0.0 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.8 | - | 1.2 | - |
| RAMSQL | 0.3 | 0.7 | 0.5 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


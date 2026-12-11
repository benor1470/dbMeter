# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 620.7 | 45.7 | 233.7 | 80.4 | 246.0 | 196.0 | **2.52×** | 8.1 · 62.0 · 6.6 · 22.8 · 18.2 · 15.7 |
| 8 | 1,229.7 | 95.3 | 369.1 | 122.5 | 369.3 | 348.8 | **3.33×** | 21.2 · 307.2 · 44.5 · 130.0 · 137.2 · 55.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 89.1 | 6.4 | 26.1 | 8.9 | 25.9 | 24.6 |
| c02_store_pivot | 87.9 | 7.2 | 26.3 | 8.6 | 26.1 | 25.4 |
| c03_margin_top | 88.6 | 6.8 | 26.6 | 8.7 | 26.0 | 24.2 |
| c04_having_band | 87.2 | 6.7 | 27.2 | 9.1 | 26.9 | 24.3 |
| c05_nested_in | 89.1 | 6.4 | 26.2 | 9.1 | 26.7 | 24.8 |
| c06_churn_not_in | 89.0 | 6.8 | 26.7 | 9.1 | 27.5 | 25.2 |
| c07_before_after | 86.8 | 6.4 | 26.6 | 9.0 | 26.8 | 24.8 |
| c08_scalar_share | 87.6 | 6.5 | 26.2 | 9.0 | 26.1 | 24.1 |
| c09_union_all | 88.6 | 6.5 | 26.1 | 8.7 | 26.4 | 24.9 |
| c10_day_region_grid | 88.1 | 6.9 | 26.0 | 8.6 | 25.6 | 25.1 |
| c11_star_month | 87.6 | 6.6 | 26.0 | 8.7 | 26.5 | 24.6 |
| c12_distinct | 88.7 | 6.5 | 27.2 | 8.9 | 25.4 | 24.7 |
| c13_id_range | 88.6 | 7.0 | 26.8 | 8.8 | 26.4 | 25.6 |
| c14_customer_history | 88.4 | 6.8 | 26.2 | 8.7 | 26.9 | 25.2 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 47.5 | 58.9 |
| IRDB | 92.7 | 78.8 |
| IRDB, no subquery cache | 73.1 | 105.5 |
| DuckDB | 238.9 | 6.7 |
| ClickHouse | 71.1 | 31.0 |
| RAMSQL | 619.9 | 8.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 11.3 | - | 0.4 | - |
| IRDB, no subquery cache | -0.2 | -0.2 | - | 0.3 | - |
| DuckDB | 0.0 | 0.2 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 2.1 | - | 1.3 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 671.3 | 48.3 | 250.4 | 84.8 | 253.2 | 195.4 | **2.65×** | 6.6 · 57.9 · 6.1 · 21.8 · 16.3 · 16.6 |
| 8 | 1,285.2 | 91.4 | 388.3 | 130.2 | 386.4 | 346.1 | **3.31×** | 18.2 · 331.8 · 41.5 · 123.9 · 153.6 · 55.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.8 | 6.6 | 27.8 | 9.5 | 26.6 | 24.9 |
| c02_store_pivot | 92.5 | 6.8 | 28.2 | 9.0 | 27.9 | 25.1 |
| c03_margin_top | 90.9 | 6.4 | 27.3 | 9.4 | 26.9 | 24.4 |
| c04_having_band | 90.0 | 6.2 | 26.7 | 8.9 | 26.6 | 25.3 |
| c05_nested_in | 92.8 | 6.5 | 27.8 | 8.9 | 27.5 | 24.9 |
| c06_churn_not_in | 91.5 | 6.4 | 27.4 | 9.1 | 27.6 | 24.8 |
| c07_before_after | 92.6 | 6.7 | 28.1 | 8.7 | 27.2 | 24.3 |
| c08_scalar_share | 91.2 | 6.7 | 28.2 | 9.5 | 27.7 | 24.8 |
| c09_union_all | 90.7 | 6.1 | 27.6 | 9.2 | 27.7 | 24.7 |
| c10_day_region_grid | 92.4 | 7.1 | 27.5 | 9.5 | 28.4 | 25.9 |
| c11_star_month | 90.9 | 6.2 | 26.9 | 9.7 | 27.2 | 24.5 |
| c12_distinct | 90.9 | 6.6 | 27.8 | 8.6 | 26.8 | 24.6 |
| c13_id_range | 94.1 | 7.1 | 28.4 | 9.3 | 26.8 | 25.4 |
| c14_customer_history | 94.0 | 6.3 | 27.6 | 8.5 | 27.5 | 24.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 46.9 | 56.8 |
| IRDB | 88.4 | 89.1 |
| IRDB, no subquery cache | 95.9 | 76.8 |
| DuckDB | 242.9 | 6.0 |
| ClickHouse | 70.7 | 28.9 |
| RAMSQL | 641.6 | 6.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.2 | 0.5 | - | 0.3 | - |
| IRDB | 0.3 | 10.7 | - | 0.4 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.4 | - | 0.6 | - |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


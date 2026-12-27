# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 499.8 | 34.8 | 187.2 | 65.1 | 196.8 | 160.4 | **2.54×** | 8.3 · 80.9 · 8.1 · 27.4 · 23.8 · 18.7 |
| 8 | 935.2 | 69.9 | 298.9 | 96.2 | 299.6 | 278.8 | **3.12×** | 24.8 · 430.1 · 53.8 · 161.8 · 119.8 · 65.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 67.2 | 4.7 | 20.8 | 6.8 | 22.1 | 20.3 |
| c02_store_pivot | 66.0 | 5.0 | 21.1 | 6.7 | 20.3 | 19.9 |
| c03_margin_top | 67.7 | 4.9 | 20.9 | 6.8 | 21.7 | 19.5 |
| c04_having_band | 67.2 | 5.1 | 20.8 | 7.0 | 20.8 | 20.3 |
| c05_nested_in | 65.8 | 5.1 | 20.3 | 6.6 | 20.6 | 19.8 |
| c06_churn_not_in | 67.9 | 5.3 | 21.6 | 6.7 | 21.3 | 19.2 |
| c07_before_after | 65.9 | 4.8 | 20.8 | 7.2 | 21.3 | 20.2 |
| c08_scalar_share | 66.4 | 5.2 | 21.2 | 6.6 | 21.1 | 20.4 |
| c09_union_all | 67.1 | 5.0 | 21.3 | 7.0 | 20.7 | 20.0 |
| c10_day_region_grid | 66.9 | 4.5 | 20.8 | 6.9 | 21.3 | 20.2 |
| c11_star_month | 65.4 | 5.0 | 21.4 | 6.8 | 21.1 | 20.0 |
| c12_distinct | 68.5 | 5.0 | 20.9 | 6.5 | 21.1 | 20.1 |
| c13_id_range | 66.5 | 5.1 | 21.3 | 7.0 | 21.4 | 19.7 |
| c14_customer_history | 66.7 | 4.9 | 21.2 | 6.6 | 22.0 | 20.0 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 34.1 | 89.1 |
| IRDB | 55.5 | 133.1 |
| IRDB, no subquery cache | 54.8 | 153.6 |
| DuckDB | 183.0 | 8.3 |
| ClickHouse | 52.4 | 38.4 |
| RAMSQL | 430.1 | 9.3 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 8.7 | - | 0.3 | - |
| IRDB, no subquery cache | -7.8 | -7.7 | - | 0.3 | - |
| DuckDB | -0.0 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.6 | - | 1.1 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


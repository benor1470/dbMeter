# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 466.9 | 38.2 | 153.2 | 53.2 | 151.0 | 129.4 | **3.05×** | 9.6 · 72.7 · 9.9 · 32.0 · 32.0 · 25.3 |
| 8 | 879.9 | 71.0 | 235.6 | 79.3 | 237.3 | 224.8 | **3.71×** | 30.0 · 397.3 · 66.6 · 186.4 · 115.7 · 85.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 62.4 | 5.2 | 16.5 | 5.8 | 17.1 | 16.3 |
| c02_store_pivot | 63.6 | 5.3 | 16.5 | 5.8 | 17.0 | 16.5 |
| c03_margin_top | 63.6 | 5.3 | 16.9 | 5.6 | 17.1 | 16.4 |
| c04_having_band | 62.9 | 4.7 | 16.9 | 5.9 | 16.7 | 16.2 |
| c05_nested_in | 63.1 | 5.2 | 16.4 | 5.7 | 17.0 | 16.2 |
| c06_churn_not_in | 63.3 | 4.9 | 16.4 | 5.6 | 17.1 | 15.9 |
| c07_before_after | 64.1 | 5.0 | 17.1 | 5.5 | 17.1 | 15.9 |
| c08_scalar_share | 62.8 | 5.2 | 17.5 | 5.7 | 16.5 | 15.8 |
| c09_union_all | 61.3 | 5.4 | 16.6 | 5.8 | 17.2 | 16.1 |
| c10_day_region_grid | 62.8 | 4.9 | 16.9 | 5.6 | 17.2 | 15.8 |
| c11_star_month | 63.3 | 5.0 | 17.1 | 5.6 | 16.3 | 15.7 |
| c12_distinct | 64.2 | 5.2 | 16.8 | 5.6 | 16.9 | 15.9 |
| c13_id_range | 62.3 | 4.8 | 16.9 | 5.7 | 16.9 | 15.9 |
| c14_customer_history | 63.1 | 5.1 | 16.8 | 5.8 | 17.2 | 16.1 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 36.4 | 78.8 |
| IRDB | 34.4 | 243.7 |
| IRDB, no subquery cache | 34.1 | 247.8 |
| DuckDB | 147.3 | 9.9 |
| ClickHouse | 44.3 | 46.6 |
| RAMSQL | 438.2 | 10.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 6.3 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.0 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.4 | - | 0.8 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 691.3 | 37.1 | 215.7 | 86.9 | 225.6 | 176.2 | **3.06×** | 6.5 · 70.7 · 7.2 · 21.2 · 19.2 · 17.2 |
| 8 | 1,471.7 | 73.8 | 354.6 | 128.0 | 347.2 | 314.2 | **4.15×** | 17.7 · 413.7 · 45.6 · 128.0 · 145.4 · 60.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 103.6 | 5.2 | 24.2 | 9.0 | 23.8 | 22.6 |
| c02_store_pivot | 105.4 | 5.1 | 25.0 | 8.8 | 25.3 | 22.8 |
| c03_margin_top | 105.3 | 5.3 | 24.9 | 9.3 | 25.6 | 22.8 |
| c04_having_band | 104.6 | 5.2 | 25.1 | 8.9 | 25.4 | 22.5 |
| c05_nested_in | 106.5 | 5.2 | 25.8 | 9.3 | 24.3 | 22.6 |
| c06_churn_not_in | 102.0 | 5.4 | 24.6 | 9.2 | 24.8 | 22.5 |
| c07_before_after | 106.4 | 5.0 | 26.3 | 9.1 | 24.4 | 22.5 |
| c08_scalar_share | 105.9 | 5.3 | 25.2 | 9.3 | 25.6 | 22.4 |
| c09_union_all | 105.5 | 5.1 | 25.8 | 9.2 | 24.5 | 22.8 |
| c10_day_region_grid | 106.2 | 5.4 | 25.4 | 9.1 | 24.6 | 22.4 |
| c11_star_month | 104.2 | 5.3 | 24.4 | 8.8 | 24.8 | 22.0 |
| c12_distinct | 106.2 | 5.0 | 25.3 | 9.2 | 25.6 | 21.8 |
| c13_id_range | 105.3 | 5.3 | 25.1 | 8.8 | 24.7 | 22.9 |
| c14_customer_history | 104.7 | 4.9 | 25.7 | 9.1 | 23.8 | 22.6 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 35.7 | 74.8 |
| IRDB | 68.6 | 121.9 |
| IRDB, no subquery cache | 93.4 | 87.0 |
| DuckDB | 210.2 | 7.2 |
| ClickHouse | 63.6 | 33.3 |
| RAMSQL | 657.1 | 6.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 11.3 | - | 0.3 | - |
| IRDB, no subquery cache | 0.2 | 0.4 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 2.0 | - | 1.3 | - |
| RAMSQL | 0.4 | 0.7 | 0.5 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


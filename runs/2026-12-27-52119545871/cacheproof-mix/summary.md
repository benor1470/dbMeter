# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 597.9 | 49.0 | 212.9 | 77.2 | 193.9 | 168.9 | **2.81×** | 7.1 · 53.8 · 7.1 · 22.8 · 21.8 · 18.2 |
| 8 | 1,229.1 | 99.1 | 345.4 | 113.7 | 299.9 | 284.2 | **3.56×** | 17.7 · 290.8 · 46.6 · 137.2 · 107.5 · 64.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 87.3 | 7.0 | 23.7 | 8.8 | 20.5 | 20.8 |
| c02_store_pivot | 87.7 | 6.7 | 24.8 | 8.5 | 21.6 | 20.2 |
| c03_margin_top | 88.0 | 6.6 | 25.4 | 7.6 | 21.3 | 20.2 |
| c04_having_band | 88.7 | 6.9 | 24.4 | 8.4 | 21.3 | 20.0 |
| c05_nested_in | 89.6 | 7.0 | 24.9 | 7.9 | 20.2 | 20.7 |
| c06_churn_not_in | 88.1 | 6.9 | 24.6 | 7.9 | 21.0 | 20.2 |
| c07_before_after | 86.0 | 7.3 | 24.3 | 7.9 | 21.4 | 20.8 |
| c08_scalar_share | 87.6 | 7.2 | 24.4 | 7.8 | 21.6 | 20.6 |
| c09_union_all | 86.9 | 7.0 | 24.2 | 8.7 | 21.4 | 19.8 |
| c10_day_region_grid | 89.2 | 7.1 | 24.2 | 8.4 | 21.8 | 20.1 |
| c11_star_month | 88.0 | 7.3 | 24.2 | 8.2 | 20.6 | 20.5 |
| c12_distinct | 87.0 | 7.1 | 24.5 | 8.2 | 21.3 | 20.9 |
| c13_id_range | 88.4 | 6.9 | 24.8 | 8.0 | 21.6 | 20.7 |
| c14_customer_history | 86.4 | 7.3 | 24.5 | 8.0 | 22.1 | 20.2 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 49.5 | 52.7 |
| IRDB | 53.0 | 153.6 |
| IRDB, no subquery cache | 64.2 | 126.0 |
| DuckDB | 203.6 | 7.4 |
| ClickHouse | 63.6 | 32.5 |
| RAMSQL | 542.0 | 7.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 8.7 | - | 0.3 | - |
| IRDB, no subquery cache | 0.1 | 0.2 | - | 0.3 | - |
| DuckDB | 0.0 | 0.2 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.8 | - | 1.2 | - |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 8 clients: 1 wrong


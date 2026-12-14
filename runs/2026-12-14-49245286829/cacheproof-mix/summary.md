# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 457.8 | 37.8 | 195.0 | 67.0 | 194.4 | 160.1 | **2.35×** | 9.1 · 76.8 · 7.7 · 26.9 · 22.3 · 18.2 |
| 8 | 912.6 | 74.1 | 300.3 | 96.0 | 303.1 | 282.3 | **3.01×** | 24.8 · 397.3 · 53.8 · 161.8 · 123.9 · 65.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 65.9 | 5.1 | 22.1 | 6.9 | 21.2 | 19.7 |
| c02_store_pivot | 64.2 | 5.5 | 22.2 | 7.3 | 21.7 | 20.3 |
| c03_margin_top | 65.5 | 5.4 | 21.3 | 7.0 | 21.3 | 20.0 |
| c04_having_band | 64.4 | 5.1 | 21.5 | 6.7 | 21.1 | 20.4 |
| c05_nested_in | 64.2 | 5.2 | 21.4 | 6.6 | 21.7 | 19.6 |
| c06_churn_not_in | 64.9 | 5.3 | 21.3 | 7.0 | 21.7 | 20.6 |
| c07_before_after | 66.5 | 5.3 | 21.4 | 6.6 | 21.6 | 19.9 |
| c08_scalar_share | 63.8 | 5.7 | 21.4 | 6.6 | 21.5 | 20.2 |
| c09_union_all | 65.4 | 5.6 | 20.3 | 6.7 | 21.6 | 20.0 |
| c10_day_region_grid | 65.7 | 5.6 | 21.2 | 7.1 | 21.7 | 20.2 |
| c11_star_month | 65.1 | 5.2 | 21.9 | 6.8 | 21.7 | 19.3 |
| c12_distinct | 65.2 | 5.4 | 21.5 | 7.2 | 21.3 | 20.2 |
| c13_id_range | 64.1 | 5.3 | 21.2 | 6.8 | 21.9 | 20.0 |
| c14_customer_history | 64.4 | 5.1 | 21.7 | 6.9 | 21.5 | 20.2 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 37.9 | 74.8 |
| IRDB | 59.5 | 123.9 |
| IRDB, no subquery cache | 54.7 | 137.2 |
| DuckDB | 195.9 | 7.6 |
| ClickHouse | 55.1 | 40.4 |
| RAMSQL | 442.2 | 9.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 8.7 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.6 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.6 | - | 1.0 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


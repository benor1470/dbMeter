# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 505.5 | 36.1 | 177.1 | 63.2 | 193.6 | 156.0 | **2.61×** | 8.0 · 76.8 · 8.8 · 28.4 · 22.3 · 18.7 |
| 8 | 935.6 | 71.2 | 289.8 | 91.5 | 291.4 | 272.7 | **3.21×** | 26.9 · 430.1 · 54.8 · 165.9 · 119.8 · 66.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 67.6 | 5.1 | 20.8 | 6.6 | 20.6 | 19.4 |
| c02_store_pivot | 69.4 | 5.1 | 20.1 | 6.5 | 20.7 | 19.7 |
| c03_margin_top | 67.4 | 5.3 | 20.0 | 6.8 | 21.2 | 19.6 |
| c04_having_band | 67.2 | 5.0 | 20.0 | 6.4 | 21.3 | 19.6 |
| c05_nested_in | 64.7 | 4.7 | 20.5 | 6.3 | 20.4 | 19.6 |
| c06_churn_not_in | 66.1 | 5.0 | 20.8 | 6.6 | 20.2 | 19.3 |
| c07_before_after | 66.7 | 4.9 | 20.3 | 6.5 | 20.9 | 18.7 |
| c08_scalar_share | 66.9 | 4.8 | 21.2 | 6.3 | 21.2 | 19.3 |
| c09_union_all | 68.0 | 4.6 | 20.5 | 7.0 | 19.9 | 19.7 |
| c10_day_region_grid | 66.5 | 5.2 | 20.9 | 6.9 | 20.4 | 19.7 |
| c11_star_month | 66.0 | 5.0 | 20.8 | 6.4 | 21.2 | 19.3 |
| c12_distinct | 65.8 | 5.2 | 20.4 | 6.1 | 20.2 | 19.4 |
| c13_id_range | 67.5 | 5.1 | 21.0 | 6.5 | 21.3 | 19.5 |
| c14_customer_history | 65.7 | 4.8 | 20.8 | 6.7 | 20.7 | 19.4 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 34.5 | 82.9 |
| IRDB | 54.3 | 157.7 |
| IRDB, no subquery cache | 57.3 | 153.6 |
| DuckDB | 175.3 | 8.8 |
| ClickHouse | 49.4 | 44.5 |
| RAMSQL | 441.2 | 8.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 8.1 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.6 | - | 0.3 | - |
| DuckDB | 0.0 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.6 | - | 1.0 | - |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 421.4 | 33.1 | 156.7 | 54.9 | 163.7 | 142.7 | **2.57×** | 10.6 · 89.1 · 9.9 · 33.3 · 24.8 · 21.2 |
| 8 | 807.5 | 62.9 | 233.5 | 79.0 | 247.3 | 238.2 | **3.26×** | 33.3 · 479.2 · 68.6 · 190.5 · 119.8 · 76.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 57.3 | 4.4 | 16.9 | 5.7 | 17.9 | 17.0 |
| c02_store_pivot | 58.2 | 4.7 | 16.9 | 5.8 | 17.7 | 17.2 |
| c03_margin_top | 57.9 | 4.3 | 16.8 | 5.7 | 17.4 | 17.6 |
| c04_having_band | 56.7 | 4.6 | 16.5 | 5.6 | 17.7 | 17.0 |
| c05_nested_in | 57.3 | 4.6 | 16.0 | 6.1 | 17.9 | 16.9 |
| c06_churn_not_in | 58.6 | 4.8 | 16.6 | 5.7 | 17.4 | 16.2 |
| c07_before_after | 57.3 | 4.3 | 16.1 | 5.3 | 17.4 | 17.4 |
| c08_scalar_share | 58.0 | 4.5 | 16.7 | 5.5 | 18.0 | 17.2 |
| c09_union_all | 57.4 | 4.6 | 16.9 | 6.0 | 17.9 | 16.9 |
| c10_day_region_grid | 57.9 | 4.6 | 16.4 | 5.4 | 17.5 | 16.7 |
| c11_star_month | 58.9 | 4.4 | 16.6 | 5.6 | 18.1 | 17.1 |
| c12_distinct | 57.6 | 4.5 | 16.7 | 5.7 | 17.8 | 16.7 |
| c13_id_range | 57.7 | 4.7 | 16.3 | 5.2 | 17.9 | 17.2 |
| c14_customer_history | 57.4 | 4.1 | 17.3 | 5.3 | 18.3 | 16.9 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 32.0 | 99.3 |
| IRDB | 27.4 | 340.0 |
| IRDB, no subquery cache | 29.6 | 299.0 |
| DuckDB | 155.0 | 9.9 |
| ClickHouse | 41.2 | 50.7 |
| RAMSQL | 378.0 | 11.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 6.3 | - | 0.3 | - |
| IRDB, no subquery cache | -5.6 | -5.3 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.5 | - | 0.9 | - |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


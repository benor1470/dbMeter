# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 456.7 | 33.3 | 160.1 | 56.3 | 166.0 | 138.9 | **2.75×** | 9.3 · 89.1 · 9.6 · 31.5 · 24.8 · 22.3 |
| 8 | 894.5 | 64.0 | 235.4 | 81.8 | 251.4 | 240.6 | **3.56×** | 25.9 · 462.8 · 66.6 · 190.5 · 117.8 · 76.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 64.7 | 4.7 | 17.0 | 5.9 | 18.4 | 17.0 |
| c02_store_pivot | 63.5 | 4.5 | 16.4 | 5.9 | 18.2 | 17.6 |
| c03_margin_top | 64.2 | 4.6 | 17.1 | 5.9 | 18.3 | 17.7 |
| c04_having_band | 64.9 | 4.8 | 16.0 | 6.0 | 17.5 | 17.4 |
| c05_nested_in | 63.7 | 4.7 | 17.2 | 5.9 | 18.7 | 16.7 |
| c06_churn_not_in | 64.3 | 4.5 | 16.7 | 6.0 | 17.9 | 16.8 |
| c07_before_after | 63.8 | 4.4 | 17.0 | 5.6 | 17.7 | 16.0 |
| c08_scalar_share | 63.8 | 4.7 | 16.4 | 5.9 | 18.0 | 16.9 |
| c09_union_all | 64.5 | 4.6 | 17.2 | 6.0 | 17.7 | 17.2 |
| c10_day_region_grid | 63.9 | 4.6 | 16.9 | 6.0 | 18.0 | 16.9 |
| c11_star_month | 62.5 | 4.3 | 17.3 | 5.8 | 17.6 | 17.6 |
| c12_distinct | 64.1 | 4.6 | 16.5 | 5.9 | 18.0 | 17.3 |
| c13_id_range | 62.7 | 4.4 | 16.9 | 6.0 | 17.7 | 17.3 |
| c14_customer_history | 64.1 | 4.6 | 16.8 | 5.4 | 18.0 | 17.1 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 32.1 | 99.3 |
| IRDB | 30.2 | 274.4 |
| IRDB, no subquery cache | 30.3 | 290.8 |
| DuckDB | 156.6 | 9.9 |
| ClickHouse | 44.5 | 47.6 |
| RAMSQL | 410.1 | 10.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.3 | 6.6 | - | 0.3 | - |
| IRDB, no subquery cache | -5.6 | -5.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.4 | - | 0.8 | - |
| RAMSQL | 0.4 | 0.7 | 0.5 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


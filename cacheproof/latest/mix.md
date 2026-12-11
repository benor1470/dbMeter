# Cache-proof comparison: Mixed templates, 1 and 8 clients

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 522.0 | 44.5 | 167.1 | 61.4 | 164.1 | 146.4 | **3.12×** | 8.3 · 66.6 · 9.1 · 28.9 · 28.9 · 23.8 |
| 8 | 986.4 | 83.8 | 258.7 | 89.4 | 256.5 | 248.1 | **3.81×** | 22.8 · 340.0 · 62.0 · 165.9 · 111.6 · 76.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 70.6 | 5.8 | 18.5 | 6.5 | 18.0 | 18.0 |
| c02_store_pivot | 70.1 | 6.0 | 18.8 | 6.1 | 18.7 | 18.0 |
| c03_margin_top | 70.6 | 5.9 | 18.5 | 6.0 | 18.0 | 17.7 |
| c04_having_band | 70.8 | 5.8 | 19.1 | 6.4 | 18.4 | 17.7 |
| c05_nested_in | 70.0 | 5.9 | 18.6 | 6.3 | 18.4 | 17.4 |
| c06_churn_not_in | 70.1 | 6.3 | 18.6 | 6.3 | 18.7 | 17.9 |
| c07_before_after | 69.7 | 5.8 | 18.2 | 6.3 | 18.4 | 17.9 |
| c08_scalar_share | 70.2 | 5.8 | 18.2 | 6.5 | 18.8 | 18.0 |
| c09_union_all | 70.3 | 6.1 | 18.7 | 6.2 | 18.2 | 17.6 |
| c10_day_region_grid | 71.0 | 5.8 | 18.3 | 6.7 | 18.8 | 17.9 |
| c11_star_month | 71.2 | 6.1 | 18.9 | 6.6 | 17.6 | 17.5 |
| c12_distinct | 70.6 | 6.1 | 18.2 | 6.5 | 18.3 | 16.9 |
| c13_id_range | 70.6 | 6.0 | 17.9 | 6.4 | 18.4 | 17.7 |
| c14_customer_history | 69.3 | 5.9 | 18.3 | 6.1 | 17.9 | 18.1 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 41.7 | 64.0 |
| IRDB | 38.4 | 210.9 |
| IRDB, no subquery cache | 43.4 | 182.3 |
| DuckDB | 165.6 | 8.8 |
| ClickHouse | 52.1 | 42.5 |
| RAMSQL | 502.8 | 8.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 6.8 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.4 | - | 0.9 | - |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 3, 8 clients: 1 errors


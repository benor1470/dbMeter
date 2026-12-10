# Cache-proof comparison: Mixed templates, 1 and 8 clients

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 585.3 | 40.7 | 231.0 | 72.5 | 228.5 | 192.2 | **2.53×** | 8.6 · 68.6 · 6.8 · 25.3 · 19.2 · 16.6 |
| 8 | 1,110.6 | 82.5 | 351.1 | 109.7 | 360.7 | 338.8 | **3.08×** | 22.8 · 364.5 · 45.6 · 145.4 · 149.5 · 57.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 79.2 | 5.9 | 25.5 | 7.8 | 25.9 | 23.7 |
| c02_store_pivot | 80.1 | 5.4 | 25.0 | 8.1 | 25.3 | 24.1 |
| c03_margin_top | 80.0 | 5.8 | 25.7 | 8.0 | 25.3 | 24.2 |
| c04_having_band | 79.7 | 5.7 | 25.1 | 7.3 | 25.9 | 24.8 |
| c05_nested_in | 79.0 | 5.9 | 25.2 | 7.8 | 25.3 | 24.6 |
| c06_churn_not_in | 79.1 | 5.9 | 25.4 | 8.0 | 25.7 | 24.5 |
| c07_before_after | 78.4 | 6.1 | 25.8 | 7.8 | 24.9 | 24.3 |
| c08_scalar_share | 80.6 | 5.4 | 25.1 | 7.9 | 25.1 | 23.6 |
| c09_union_all | 80.5 | 6.4 | 25.2 | 7.7 | 25.5 | 24.2 |
| c10_day_region_grid | 80.3 | 5.6 | 25.3 | 8.2 | 26.2 | 24.2 |
| c11_star_month | 79.0 | 5.8 | 26.4 | 8.5 | 25.0 | 24.3 |
| c12_distinct | 78.6 | 5.9 | 24.6 | 7.6 | 25.8 | 23.9 |
| c13_id_range | 77.9 | 5.8 | 25.4 | 7.9 | 25.9 | 24.7 |
| c14_customer_history | 78.3 | 5.7 | 25.3 | 7.9 | 25.3 | 24.6 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 40.5 | 65.0 |
| IRDB | 76.5 | 101.4 |
| IRDB, no subquery cache | 99.8 | 74.8 |
| DuckDB | 215.1 | 6.8 |
| ClickHouse | 63.1 | 32.5 |
| RAMSQL | 560.0 | 8.3 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 10.3 | - | 0.3 | - |
| IRDB, no subquery cache | 0.2 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.8 | - | 1.1 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 3, 1 clients: 1 errors


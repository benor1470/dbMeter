# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,227.4 | 92.1 | 327.2 | 100.8 | 298.4 | 296.9 | **3.75×** | 43.5 · 1024.0 · 149.5 · 438.3 · 239.6 · 149.5 |
| 48 | 1,223.8 | 89.0 | 330.2 | 98.2 | 310.1 | 309.9 | **3.71×** | 80.9 · 2048.0 · 340.0 · 860.2 · 348.2 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 87.1 | 6.5 | 23.2 | 6.6 | 22.3 | 21.8 |
| c02_store_pivot | 87.7 | 6.3 | 23.7 | 7.0 | 21.7 | 21.6 |
| c03_margin_top | 88.3 | 6.5 | 23.2 | 7.0 | 21.5 | 21.8 |
| c04_having_band | 87.7 | 6.3 | 23.8 | 6.8 | 22.3 | 22.3 |
| c05_nested_in | 87.9 | 6.5 | 23.8 | 7.2 | 22.3 | 22.6 |
| c06_churn_not_in | 87.3 | 6.4 | 23.3 | 7.1 | 22.3 | 22.0 |
| c07_before_after | 88.7 | 6.5 | 23.8 | 7.2 | 21.9 | 21.7 |
| c08_scalar_share | 86.1 | 6.2 | 23.5 | 6.8 | 21.6 | 22.1 |
| c09_union_all | 87.5 | 6.6 | 23.8 | 7.2 | 22.7 | 22.4 |
| c10_day_region_grid | 87.0 | 6.3 | 23.6 | 7.2 | 22.2 | 22.6 |
| c11_star_month | 88.8 | 6.4 | 23.8 | 7.0 | 22.8 | 21.8 |
| c12_distinct | 87.9 | 6.4 | 24.1 | 7.3 | 22.2 | 21.6 |
| c13_id_range | 86.6 | 6.5 | 23.6 | 6.8 | 21.5 | 22.3 |
| c14_customer_history | 87.3 | 6.1 | 24.2 | 6.8 | 22.2 | 22.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.6 | 12.4 | - | 0.4 | - |
| IRDB, no subquery cache | 0.2 | 0.9 | - | 0.3 | - |
| DuckDB | -0.0 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 2, 48 clients: 1 wrong


# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 829.1 | 64.9 | 234.1 | 77.5 | 256.0 | 258.7 | **3.24×** | 70.7 · 1392.6 · 202.8 · 548.9 · 299.0 · 178.2 |
| 48 | 821.1 | 65.3 | 236.5 | 75.7 | 261.8 | 258.4 | **3.14×** | 117.8 · 2654.2 · 430.1 · 1130.5 · 405.5 · 348.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 58.3 | 4.7 | 16.9 | 5.7 | 18.6 | 18.5 |
| c02_store_pivot | 57.4 | 4.4 | 16.9 | 5.5 | 17.9 | 18.5 |
| c03_margin_top | 59.1 | 4.4 | 16.6 | 5.7 | 18.6 | 19.1 |
| c04_having_band | 57.9 | 4.7 | 16.7 | 5.6 | 20.0 | 18.7 |
| c05_nested_in | 59.0 | 4.8 | 17.1 | 5.6 | 18.1 | 18.5 |
| c06_churn_not_in | 58.9 | 4.7 | 17.2 | 5.2 | 18.9 | 18.4 |
| c07_before_after | 58.7 | 4.7 | 16.4 | 5.5 | 18.8 | 18.2 |
| c08_scalar_share | 58.2 | 4.9 | 16.6 | 5.5 | 18.6 | 18.9 |
| c09_union_all | 59.0 | 4.7 | 16.6 | 5.7 | 18.7 | 18.3 |
| c10_day_region_grid | 58.9 | 4.7 | 16.8 | 5.3 | 18.4 | 18.0 |
| c11_star_month | 59.0 | 4.5 | 16.8 | 5.1 | 18.1 | 18.4 |
| c12_distinct | 58.6 | 4.8 | 17.3 | 5.4 | 19.4 | 18.4 |
| c13_id_range | 58.3 | 4.7 | 16.7 | 5.4 | 18.6 | 18.6 |
| c14_customer_history | 58.3 | 4.6 | 16.7 | 5.3 | 18.5 | 18.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 8.8 | - | 0.4 | - |
| IRDB, no subquery cache | 0.2 | 1.0 | - | 0.4 | - |
| DuckDB | 0.1 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.1 | - | 0.9 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


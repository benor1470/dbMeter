# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 825.9 | 64.8 | 237.1 | 78.5 | 248.9 | 254.4 | **3.32×** | 66.6 · 1359.9 · 198.7 · 548.9 · 307.2 · 170.0 |
| 48 | 822.1 | 62.9 | 236.3 | 76.2 | 255.9 | 258.7 | **3.21×** | 111.6 · 2785.3 · 430.1 · 1130.5 · 430.1 · 331.8 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 58.8 | 4.7 | 17.4 | 5.2 | 18.3 | 19.3 |
| c02_store_pivot | 57.1 | 4.6 | 16.9 | 5.5 | 18.4 | 18.9 |
| c03_margin_top | 58.3 | 4.5 | 16.6 | 5.5 | 19.1 | 18.1 |
| c04_having_band | 58.3 | 4.3 | 16.9 | 5.4 | 18.1 | 18.8 |
| c05_nested_in | 58.6 | 4.7 | 16.3 | 5.5 | 18.5 | 18.6 |
| c06_churn_not_in | 59.2 | 4.3 | 16.6 | 5.4 | 18.7 | 18.6 |
| c07_before_after | 59.7 | 4.4 | 17.0 | 5.4 | 18.3 | 18.8 |
| c08_scalar_share | 58.8 | 4.4 | 17.2 | 5.9 | 18.1 | 18.6 |
| c09_union_all | 58.0 | 4.8 | 16.2 | 5.4 | 17.5 | 18.0 |
| c10_day_region_grid | 58.7 | 4.4 | 17.1 | 5.3 | 18.8 | 18.2 |
| c11_star_month | 58.7 | 4.5 | 16.7 | 5.4 | 18.8 | 18.2 |
| c12_distinct | 58.9 | 4.6 | 16.6 | 5.6 | 18.6 | 18.6 |
| c13_id_range | 59.4 | 4.5 | 16.9 | 5.4 | 18.4 | 18.5 |
| c14_customer_history | 57.8 | 4.2 | 17.3 | 5.5 | 18.7 | 18.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 11.1 | - | 0.4 | - |
| IRDB, no subquery cache | 0.1 | 0.5 | - | 0.4 | - |
| DuckDB | 0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.3 | 2.4 | - | 1.0 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


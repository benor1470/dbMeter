# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,224.1 | 95.1 | 394.5 | 114.9 | 368.0 | 360.7 | **3.10×** | 51.7 · 1007.6 · 130.0 · 397.3 · 243.7 · 128.0 |
| 48 | 1,250.8 | 92.1 | 397.1 | 112.5 | 368.2 | 378.0 | **3.15×** | 78.8 · 2015.2 · 307.2 · 811.0 · 389.1 · 235.5 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.0 | 6.4 | 28.2 | 8.4 | 26.4 | 26.8 |
| c02_store_pivot | 88.6 | 6.3 | 28.4 | 8.0 | 25.7 | 27.0 |
| c03_margin_top | 89.0 | 6.2 | 28.0 | 8.1 | 27.3 | 27.1 |
| c04_having_band | 90.2 | 6.3 | 28.0 | 8.2 | 26.3 | 26.8 |
| c05_nested_in | 88.4 | 6.5 | 28.0 | 7.8 | 27.0 | 28.5 |
| c06_churn_not_in | 89.7 | 7.0 | 28.7 | 8.0 | 27.1 | 28.3 |
| c07_before_after | 88.4 | 6.4 | 28.2 | 8.4 | 26.6 | 26.4 |
| c08_scalar_share | 89.1 | 6.6 | 28.4 | 7.8 | 27.0 | 25.6 |
| c09_union_all | 88.5 | 6.3 | 28.6 | 8.3 | 26.7 | 25.9 |
| c10_day_region_grid | 88.0 | 6.7 | 28.7 | 7.8 | 26.3 | 26.5 |
| c11_star_month | 90.4 | 6.7 | 29.0 | 8.1 | 25.7 | 27.7 |
| c12_distinct | 89.8 | 6.5 | 28.5 | 7.9 | 26.6 | 26.8 |
| c13_id_range | 90.7 | 6.0 | 27.8 | 8.0 | 26.2 | 26.8 |
| c14_customer_history | 88.4 | 6.5 | 28.0 | 8.2 | 25.9 | 27.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.5 | 13.2 | - | 0.4 | - |
| IRDB, no subquery cache | -0.0 | 0.3 | - | 0.4 | - |
| DuckDB | -0.0 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.3 | 2.7 | - | 1.3 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 2, 48 clients: 1 errors


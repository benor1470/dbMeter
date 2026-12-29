# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,455.9 | 72.8 | 320.1 | 102.3 | 324.0 | 348.4 | **4.49×** | 39.4 · 1359.9 · 153.6 · 446.5 · 274.4 · 137.2 |
| 48 | 1,342.1 | 76.2 | 328.3 | 102.4 | 349.3 | 333.4 | **3.84×** | 85.0 · 2457.6 · 348.2 · 860.2 · 430.1 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 97.3 | 5.6 | 23.7 | 7.4 | 23.8 | 23.5 |
| c02_store_pivot | 94.7 | 5.6 | 24.0 | 7.2 | 24.0 | 23.6 |
| c03_margin_top | 97.6 | 5.3 | 23.5 | 7.3 | 24.6 | 24.1 |
| c04_having_band | 95.3 | 5.4 | 23.9 | 7.2 | 24.5 | 23.1 |
| c05_nested_in | 97.1 | 5.3 | 24.4 | 7.2 | 24.5 | 23.3 |
| c06_churn_not_in | 97.2 | 5.5 | 23.2 | 6.8 | 25.1 | 24.2 |
| c07_before_after | 96.7 | 5.1 | 23.5 | 7.3 | 25.6 | 24.5 |
| c08_scalar_share | 94.4 | 5.5 | 23.7 | 7.5 | 25.1 | 23.7 |
| c09_union_all | 94.9 | 5.7 | 23.1 | 7.0 | 24.9 | 23.2 |
| c10_day_region_grid | 96.6 | 5.5 | 23.5 | 6.9 | 25.0 | 23.8 |
| c11_star_month | 95.4 | 5.7 | 22.8 | 7.3 | 25.1 | 23.1 |
| c12_distinct | 96.9 | 5.6 | 23.2 | 7.4 | 23.7 | 23.2 |
| c13_id_range | 96.0 | 5.4 | 23.9 | 7.2 | 26.3 | 23.5 |
| c14_customer_history | 95.0 | 5.4 | 23.9 | 7.4 | 26.3 | 24.3 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.5 | 13.1 | - | 0.4 | - |
| IRDB, no subquery cache | -11.7 | -11.3 | - | 0.4 | - |
| DuckDB | -0.1 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| RAMSQL | 0.3 | 0.8 | 0.5 | 0.5 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 2, 48 clients: 1 errors


# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,001.5 | 77.0 | 300.0 | 92.2 | 302.3 | 314.5 | **3.31×** | 57.9 · 1196.0 · 161.8 · 471.0 · 290.8 · 145.4 |
| 48 | 999.7 | 76.5 | 301.4 | 90.1 | 319.3 | 318.2 | **3.13×** | 91.1 · 2326.5 · 364.5 · 942.1 · 364.5 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 71.1 | 5.4 | 21.4 | 6.0 | 21.8 | 22.3 |
| c02_store_pivot | 72.2 | 5.6 | 21.7 | 6.9 | 22.9 | 22.8 |
| c03_margin_top | 70.6 | 5.2 | 22.3 | 6.5 | 23.2 | 23.0 |
| c04_having_band | 72.0 | 5.3 | 21.4 | 6.4 | 23.3 | 22.9 |
| c05_nested_in | 71.5 | 5.5 | 21.7 | 6.4 | 22.5 | 22.1 |
| c06_churn_not_in | 71.7 | 5.7 | 21.4 | 6.2 | 22.9 | 22.9 |
| c07_before_after | 71.7 | 5.5 | 21.7 | 6.5 | 22.7 | 22.2 |
| c08_scalar_share | 72.2 | 5.2 | 21.2 | 6.5 | 22.5 | 21.9 |
| c09_union_all | 71.1 | 5.8 | 21.3 | 6.2 | 22.5 | 22.9 |
| c10_day_region_grid | 71.9 | 5.3 | 21.5 | 6.8 | 22.4 | 23.0 |
| c11_star_month | 70.7 | 5.1 | 22.3 | 6.9 | 23.2 | 23.2 |
| c12_distinct | 70.5 | 5.4 | 21.5 | 6.2 | 22.5 | 24.1 |
| c13_id_range | 71.7 | 5.3 | 22.3 | 6.3 | 22.6 | 22.5 |
| c14_customer_history | 71.3 | 5.6 | 21.7 | 6.6 | 23.2 | 22.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 12.8 | - | 0.4 | - |
| IRDB, no subquery cache | -11.8 | -11.2 | - | 0.4 | - |
| DuckDB | 0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 48 clients: 1 wrong


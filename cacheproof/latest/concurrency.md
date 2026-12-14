# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,267.8 | 101.9 | 342.1 | 107.8 | 309.7 | 309.6 | **3.71×** | 44.5 · 876.5 · 145.4 · 405.5 · 219.1 · 141.3 |
| 48 | 1,259.2 | 109.7 | 341.1 | 101.2 | 321.4 | 320.4 | **3.69×** | 66.6 · 1622.0 · 331.8 · 860.2 · 315.4 · 256.0 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 88.8 | 7.6 | 24.4 | 7.2 | 22.6 | 23.6 |
| c02_store_pivot | 89.6 | 7.6 | 24.3 | 7.3 | 22.5 | 23.5 |
| c03_margin_top | 90.5 | 8.2 | 24.5 | 7.2 | 23.1 | 22.6 |
| c04_having_band | 89.8 | 7.8 | 24.6 | 7.2 | 22.7 | 22.8 |
| c05_nested_in | 91.2 | 8.1 | 24.8 | 7.2 | 23.6 | 23.6 |
| c06_churn_not_in | 88.8 | 7.6 | 24.3 | 7.1 | 22.6 | 23.3 |
| c07_before_after | 89.9 | 7.8 | 24.5 | 7.3 | 22.4 | 22.0 |
| c08_scalar_share | 89.7 | 8.2 | 24.7 | 7.1 | 22.4 | 22.7 |
| c09_union_all | 90.8 | 7.9 | 24.2 | 7.4 | 22.6 | 23.1 |
| c10_day_region_grid | 89.7 | 7.5 | 24.3 | 7.6 | 22.4 | 22.6 |
| c11_star_month | 90.4 | 7.8 | 23.6 | 7.4 | 23.8 | 22.7 |
| c12_distinct | 91.0 | 7.3 | 24.2 | 7.5 | 23.7 | 22.6 |
| c13_id_range | 90.6 | 8.1 | 22.7 | 7.3 | 23.3 | 23.1 |
| c14_customer_history | 88.9 | 7.6 | 24.2 | 7.2 | 22.8 | 23.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 1.0 | - | 0.3 | - |
| IRDB | 0.4 | 12.7 | - | 0.4 | - |
| IRDB, no subquery cache | -0.3 | 0.5 | - | 0.4 | - |
| DuckDB | 0.1 | 0.6 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.3 | - | 0.9 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 2, 48 clients: 1 errors
- IRDB trial 3, 24 clients: 1 wrong


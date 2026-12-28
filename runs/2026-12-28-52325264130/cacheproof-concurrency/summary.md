# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,151.1 | 73.5 | 298.3 | 91.4 | 297.9 | 309.3 | **3.86×** | 52.7 · 1228.8 · 161.8 · 471.0 · 290.8 · 153.6 |
| 48 | 1,142.4 | 74.1 | 299.7 | 89.5 | 309.8 | 311.9 | **3.69×** | 103.4 · 2392.1 · 364.5 · 974.8 · 372.7 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 81.2 | 5.0 | 21.4 | 6.5 | 21.8 | 22.7 |
| c02_store_pivot | 81.6 | 5.4 | 21.7 | 6.3 | 22.2 | 21.6 |
| c03_margin_top | 80.9 | 5.3 | 21.9 | 6.5 | 22.1 | 22.8 |
| c04_having_band | 81.7 | 5.3 | 20.7 | 6.4 | 22.3 | 22.7 |
| c05_nested_in | 83.0 | 5.3 | 22.4 | 6.1 | 22.9 | 21.9 |
| c06_churn_not_in | 82.4 | 5.4 | 21.9 | 6.8 | 22.2 | 22.3 |
| c07_before_after | 80.4 | 5.6 | 20.7 | 6.2 | 22.0 | 22.4 |
| c08_scalar_share | 81.5 | 5.2 | 21.2 | 6.6 | 21.8 | 22.1 |
| c09_union_all | 80.8 | 5.3 | 21.6 | 6.6 | 21.9 | 22.1 |
| c10_day_region_grid | 82.1 | 5.4 | 21.7 | 6.4 | 22.1 | 22.4 |
| c11_star_month | 81.8 | 5.5 | 21.3 | 6.4 | 22.4 | 22.2 |
| c12_distinct | 80.4 | 5.3 | 21.3 | 6.3 | 22.3 | 22.2 |
| c13_id_range | 82.6 | 5.5 | 20.9 | 6.5 | 22.6 | 23.3 |
| c14_customer_history | 82.2 | 4.9 | 21.5 | 6.3 | 21.5 | 22.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.3 | 12.8 | - | 0.4 | - |
| IRDB, no subquery cache | 0.3 | 1.0 | - | 0.4 | - |
| DuckDB | -0.0 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.3 | - | 1.0 | - |
| RAMSQL | 0.3 | 0.8 | 0.5 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 48 clients: 1 wrong


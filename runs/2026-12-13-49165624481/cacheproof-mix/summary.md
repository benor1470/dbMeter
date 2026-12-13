# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 441.0 | 33.7 | 159.5 | 56.0 | 164.4 | 143.3 | **2.68×** | 9.3 · 89.1 · 9.9 · 32.0 · 25.3 · 21.2 |
| 8 | 782.8 | 63.4 | 237.2 | 81.6 | 251.9 | 240.8 | **3.11×** | 35.3 · 462.8 · 66.6 · 186.4 · 128.0 · 76.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 54.8 | 4.6 | 17.0 | 5.9 | 18.7 | 17.1 |
| c02_store_pivot | 55.8 | 4.7 | 16.3 | 6.0 | 17.8 | 17.4 |
| c03_margin_top | 55.3 | 4.6 | 17.2 | 6.1 | 17.8 | 17.0 |
| c04_having_band | 57.3 | 4.8 | 16.6 | 5.8 | 18.0 | 16.8 |
| c05_nested_in | 55.5 | 4.6 | 16.8 | 5.3 | 18.0 | 18.1 |
| c06_churn_not_in | 58.0 | 4.6 | 16.9 | 6.2 | 18.0 | 17.0 |
| c07_before_after | 55.5 | 4.6 | 16.8 | 6.0 | 17.4 | 16.8 |
| c08_scalar_share | 56.7 | 4.6 | 16.8 | 5.7 | 17.7 | 17.5 |
| c09_union_all | 55.1 | 4.6 | 16.7 | 5.5 | 17.5 | 17.2 |
| c10_day_region_grid | 55.3 | 4.4 | 17.6 | 5.6 | 19.0 | 17.1 |
| c11_star_month | 54.2 | 4.5 | 16.7 | 5.9 | 17.7 | 17.3 |
| c12_distinct | 57.1 | 4.2 | 16.8 | 5.5 | 18.3 | 17.0 |
| c13_id_range | 56.7 | 4.4 | 17.2 | 5.7 | 17.9 | 17.2 |
| c14_customer_history | 55.5 | 4.5 | 17.7 | 5.8 | 18.0 | 17.3 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 33.0 | 95.2 |
| IRDB | 27.8 | 348.2 |
| IRDB, no subquery cache | 30.2 | 340.0 |
| DuckDB | 154.8 | 9.6 |
| ClickHouse | 46.0 | 46.6 |
| RAMSQL | 408.9 | 10.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 7.0 | - | 0.3 | - |
| IRDB, no subquery cache | 0.5 | 0.6 | - | 0.3 | - |
| DuckDB | 0.2 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.6 | - | 1.0 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 1 clients: 1 wrong


# Cache-proof comparison: Capacity: 16M sales rows on the given machine, 8 clients

**Valid evidence.**

16,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 1,500 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 73.4 | 4.2 | 20.8 | not scored | 30.7 | not scored | **2.39×** | 630.8 · 8519.7 · 843.8 · - · 471.0 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 5.3 | 0.4 | 1.5 | - | 2.0 | - |
| c02_store_pivot | 5.4 | 0.3 | 1.5 | - | 2.3 | - |
| c03_margin_top | 5.2 | 0.3 | 1.6 | - | 2.2 | - |
| c04_having_band | 5.2 | 0.3 | 1.5 | - | 2.5 | - |
| c05_nested_in | 5.1 | 0.3 | 1.5 | - | 2.2 | - |
| c06_churn_not_in | 5.0 | 0.3 | 1.5 | - | 2.2 | - |
| c07_before_after | 5.3 | 0.3 | 1.4 | - | 2.0 | - |
| c08_scalar_share | 5.3 | 0.2 | 1.5 | - | 2.0 | - |
| c09_union_all | 5.1 | 0.3 | 1.4 | - | 2.1 | - |
| c10_day_region_grid | 5.5 | 0.3 | 1.5 | - | 2.1 | - |
| c11_star_month | 5.2 | 0.2 | 1.6 | - | 2.1 | - |
| c12_distinct | 5.5 | 0.4 | 1.6 | - | 1.9 | - |
| c13_id_range | 5.1 | 0.2 | 1.4 | - | 2.2 | - |
| c14_customer_history | 4.9 | 0.3 | 1.5 | - | 2.2 | - |

### Capacity: 16,000,000 sales rows on this machine (15.6 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 2.6 |  |
| IRDB | yes | 1.8 |  |
| DuckDB | yes | 0.8 |  |
| RAMSQL | yes | 3.0 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 2.2 | 2.6 | - | 0.1 | - |
| IRDB | 1.8 | 1.8 | - | 0.1 | - |
| DuckDB | 0.8 | 0.8 | - | 0.5 | 0.4 |
| RAMSQL | 2.8 | 3.0 | 2.8 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


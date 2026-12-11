# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 176.8 | 11.9 | 57.2 | not scored | 71.1 | not scored | **2.49×** | 123.9 · 2457.6 · 307.2 · - · 219.1 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 12.4 | 0.9 | 4.0 | - | 5.3 | - |
| c02_store_pivot | 12.6 | 0.9 | 4.4 | - | 5.0 | - |
| c03_margin_top | 12.3 | 0.7 | 4.3 | - | 5.4 | - |
| c04_having_band | 12.6 | 1.1 | 4.4 | - | 4.9 | - |
| c05_nested_in | 12.2 | 0.9 | 3.7 | - | 5.2 | - |
| c06_churn_not_in | 12.2 | 0.8 | 4.2 | - | 4.8 | - |
| c07_before_after | 13.0 | 0.8 | 4.1 | - | 5.0 | - |
| c08_scalar_share | 12.8 | 0.8 | 3.9 | - | 5.0 | - |
| c09_union_all | 12.7 | 0.8 | 3.9 | - | 4.9 | - |
| c10_day_region_grid | 13.4 | 0.8 | 4.1 | - | 5.0 | - |
| c11_star_month | 12.5 | 0.8 | 4.1 | - | 4.8 | - |
| c12_distinct | 12.9 | 0.8 | 3.9 | - | 5.0 | - |
| c13_id_range | 13.3 | 0.7 | 4.2 | - | 5.5 | - |
| c14_customer_history | 12.6 | 0.9 | 4.0 | - | 5.3 | - |

### Capacity: 8,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 1.6 |  |
| IRDB | yes | 1.6 |  |
| DuckDB | yes | 0.4 |  |
| RAMSQL | yes | 3.3 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 1.4 | 1.6 | - | 0.1 | - |
| IRDB | 0.8 | 1.6 | - | 0.2 | - |
| DuckDB | 0.4 | 0.4 | - | 0.4 | 0.2 |
| RAMSQL | 3.1 | 3.3 | 3.1 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


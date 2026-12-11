# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 114.4 | 9.8 | 34.1 | not scored | 52.5 | not scored | **2.18×** | 170.0 · 3506.2 · 520.2 · - · 299.0 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 8.2 | 0.7 | 2.4 | - | 3.6 | - |
| c02_store_pivot | 8.5 | 0.6 | 2.5 | - | 3.6 | - |
| c03_margin_top | 8.5 | 0.8 | 2.4 | - | 3.7 | - |
| c04_having_band | 8.5 | 0.6 | 2.5 | - | 3.5 | - |
| c05_nested_in | 8.4 | 0.8 | 2.4 | - | 3.6 | - |
| c06_churn_not_in | 8.4 | 0.6 | 2.4 | - | 3.8 | - |
| c07_before_after | 8.5 | 0.6 | 2.5 | - | 3.7 | - |
| c08_scalar_share | 8.5 | 0.8 | 2.7 | - | 3.7 | - |
| c09_union_all | 7.9 | 0.8 | 2.4 | - | 3.7 | - |
| c10_day_region_grid | 8.2 | 0.6 | 2.5 | - | 3.5 | - |
| c11_star_month | 8.0 | 0.7 | 2.7 | - | 3.8 | - |
| c12_distinct | 7.9 | 0.7 | 2.5 | - | 3.6 | - |
| c13_id_range | 8.0 | 0.6 | 2.3 | - | 3.5 | - |
| c14_customer_history | 8.0 | 0.6 | 2.4 | - | 3.7 | - |

### Capacity: 8,000,000 sales rows on this machine (15.6 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 1.6 |  |
| IRDB | yes | 1.3 |  |
| DuckDB | yes | 0.5 |  |
| RAMSQL | yes | 3.2 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 1.5 | 1.6 | - | 0.1 | - |
| IRDB | 1.0 | 1.3 | - | 0.2 | - |
| DuckDB | 0.5 | 0.5 | - | 0.4 | 0.2 |
| RAMSQL | 3.0 | 3.2 | 3.1 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


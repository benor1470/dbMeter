# Cache-proof comparison: Capacity: 16M sales rows on the given machine, 8 clients

**Valid evidence.**

16,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 1,500 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 78.4 | 6.0 | 28.6 | not scored | 40.3 | not scored | 1.94× | 290.8 · 5570.6 · 630.8 · - · 372.7 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 5.6 | 0.5 | 1.9 | - | 2.9 | - |
| c02_store_pivot | 5.6 | 0.4 | 2.2 | - | 2.9 | - |
| c03_margin_top | 5.9 | 0.4 | 2.0 | - | 2.9 | - |
| c04_having_band | 5.3 | 0.4 | 2.0 | - | 2.9 | - |
| c05_nested_in | 5.6 | 0.5 | 2.0 | - | 2.8 | - |
| c06_churn_not_in | 5.7 | 0.4 | 2.1 | - | 2.9 | - |
| c07_before_after | 5.3 | 0.4 | 2.0 | - | 2.8 | - |
| c08_scalar_share | 5.6 | 0.3 | 2.0 | - | 2.5 | - |
| c09_union_all | 5.5 | 0.4 | 2.0 | - | 3.0 | - |
| c10_day_region_grid | 5.6 | 0.5 | 2.1 | - | 3.0 | - |
| c11_star_month | 5.8 | 0.4 | 2.1 | - | 3.0 | - |
| c12_distinct | 5.3 | 0.4 | 2.1 | - | 2.9 | - |
| c13_id_range | 5.3 | 0.5 | 2.0 | - | 2.8 | - |
| c14_customer_history | 5.7 | 0.4 | 2.1 | - | 2.6 | - |

### Capacity: 16,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 2.7 |  |
| IRDB | yes | 1.6 |  |
| DuckDB | yes | 0.7 |  |
| RAMSQL | yes | 4.5 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 2.2 | 2.7 | - | 0.1 | - |
| IRDB | 1.3 | 1.6 | - | 0.1 | - |
| DuckDB | 0.7 | 0.7 | - | 0.5 | 0.4 |
| RAMSQL | 4.3 | 4.5 | 4.4 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


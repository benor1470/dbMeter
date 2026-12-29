# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 145.4 | 9.0 | 40.8 | not scored | 57.1 | not scored | **2.55×** | 174.1 · 3768.3 · 446.5 · - · 274.4 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 10.7 | 0.8 | 3.0 | - | 4.0 | - |
| c02_store_pivot | 10.0 | 0.6 | 3.0 | - | 3.8 | - |
| c03_margin_top | 10.5 | 0.6 | 2.9 | - | 4.0 | - |
| c04_having_band | 10.2 | 0.5 | 2.7 | - | 3.8 | - |
| c05_nested_in | 9.9 | 0.6 | 2.9 | - | 3.9 | - |
| c06_churn_not_in | 10.6 | 0.5 | 2.6 | - | 4.0 | - |
| c07_before_after | 10.8 | 0.8 | 3.0 | - | 3.9 | - |
| c08_scalar_share | 10.2 | 0.7 | 2.9 | - | 3.9 | - |
| c09_union_all | 10.1 | 0.7 | 3.1 | - | 4.2 | - |
| c10_day_region_grid | 10.6 | 0.6 | 3.0 | - | 4.2 | - |
| c11_star_month | 10.1 | 0.7 | 2.7 | - | 4.1 | - |
| c12_distinct | 10.2 | 0.6 | 2.9 | - | 3.9 | - |
| c13_id_range | 10.8 | 0.6 | 2.9 | - | 4.2 | - |
| c14_customer_history | 10.1 | 0.7 | 2.9 | - | 4.1 | - |

### Capacity: 8,000,000 sales rows on this machine (15.6 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 1.5 |  |
| IRDB | yes | 1.3 |  |
| DuckDB | yes | 0.5 |  |
| RAMSQL | yes | 1.7 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 1.3 | 1.5 | - | 0.1 | - |
| IRDB | 0.9 | 1.3 | - | 0.2 | - |
| DuckDB | 0.5 | 0.5 | - | 0.4 | 0.2 |
| RAMSQL | 1.5 | 1.7 | 1.6 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


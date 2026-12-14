# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 144.8 | 12.7 | 56.2 | not scored | 72.3 | not scored | **2.00×** | 130.0 · 2392.1 · 323.6 · - · 219.1 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 10.6 | 1.0 | 3.9 | - | 5.1 | - |
| c02_store_pivot | 9.5 | 1.0 | 4.3 | - | 5.3 | - |
| c03_margin_top | 10.2 | 1.0 | 3.8 | - | 4.9 | - |
| c04_having_band | 10.7 | 0.9 | 3.9 | - | 5.0 | - |
| c05_nested_in | 10.4 | 0.9 | 4.1 | - | 5.2 | - |
| c06_churn_not_in | 10.1 | 0.9 | 4.0 | - | 5.7 | - |
| c07_before_after | 10.8 | 0.8 | 3.8 | - | 5.6 | - |
| c08_scalar_share | 10.4 | 0.9 | 4.1 | - | 5.3 | - |
| c09_union_all | 10.6 | 0.7 | 4.1 | - | 5.3 | - |
| c10_day_region_grid | 9.9 | 0.8 | 4.0 | - | 5.2 | - |
| c11_star_month | 10.6 | 0.9 | 4.1 | - | 4.7 | - |
| c12_distinct | 10.3 | 0.8 | 3.8 | - | 5.5 | - |
| c13_id_range | 10.6 | 1.0 | 3.8 | - | 5.0 | - |
| c14_customer_history | 10.7 | 1.0 | 4.2 | - | 5.1 | - |

### Capacity: 8,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 1.6 |  |
| IRDB | yes | 1.7 |  |
| DuckDB | yes | 0.6 |  |
| RAMSQL | yes | 3.4 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 1.3 | 1.6 | - | 0.1 | - |
| IRDB | 1.2 | 1.7 | - | 0.1 | - |
| DuckDB | 0.6 | 0.6 | - | 0.4 | 0.2 |
| RAMSQL | 3.2 | 3.4 | 3.1 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


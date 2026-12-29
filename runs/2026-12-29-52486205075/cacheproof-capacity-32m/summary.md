# Cache-proof comparison: Capacity: 32M sales rows on the given machine, 8 clients

**Valid evidence.**

32,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 750 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 46.4 | 2.7 | 10.5 | not scored | 15.8 | not scored | **2.93×** | 1916.9 · 9830.4 · 1654.8 · - · 942.1 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 3.1 | 0.2 | 0.9 | - | 1.0 | - |
| c02_store_pivot | 3.3 | 0.2 | 0.7 | - | 1.1 | - |
| c03_margin_top | 3.4 | 0.2 | 0.8 | - | 1.0 | - |
| c04_having_band | 3.5 | 0.2 | 0.8 | - | 1.2 | - |
| c05_nested_in | 3.4 | 0.2 | 0.7 | - | 1.1 | - |
| c06_churn_not_in | 3.5 | 0.3 | 0.7 | - | 1.1 | - |
| c07_before_after | 3.1 | 0.2 | 0.8 | - | 1.0 | - |
| c08_scalar_share | 3.3 | 0.2 | 0.7 | - | 1.1 | - |
| c09_union_all | 3.2 | 0.2 | 0.7 | - | 1.2 | - |
| c10_day_region_grid | 3.4 | 0.2 | 0.7 | - | 1.2 | - |
| c11_star_month | 3.3 | 0.2 | 0.8 | - | 1.2 | - |
| c12_distinct | 3.4 | 0.2 | 0.7 | - | 1.3 | - |
| c13_id_range | 3.1 | 0.2 | 0.9 | - | 1.2 | - |
| c14_customer_history | 3.4 | 0.2 | 0.6 | - | 1.1 | - |

### Capacity: 32,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| RAMSQL | yes | 5.6 |  |
| PostgreSQL | yes | 4.9 |  |
| DuckDB | yes | 0.7 |  |
| IRDB | yes | 2.0 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 5.4 | 5.6 | 5.3 | 0.1 | - |
| PostgreSQL | 3.1 | 4.9 | - | 0.1 | - |
| DuckDB | 0.7 | 0.7 | - | 0.7 | 0.7 |
| IRDB | 1.8 | 2.0 | - | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52364085071 (key 683fd5d7bc26)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key bf11c5d88589)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 23dc16956e4b)


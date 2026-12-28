# Cache-proof comparison: Capacity: 32M sales rows on the given machine, 8 clients

**Valid evidence.**

32,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL None storage; 750 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | not scored | 2.7 | 14.4 | not scored | 21.5 | not scored | - | - · 10092.5 · 1228.8 · - · 663.6 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | - | 0.2 | 0.9 | - | 1.5 | - |
| c02_store_pivot | - | 0.2 | 0.9 | - | 1.4 | - |
| c03_margin_top | - | 0.2 | 1.2 | - | 1.4 | - |
| c04_having_band | - | 0.2 | 1.0 | - | 1.6 | - |
| c05_nested_in | - | 0.2 | 1.0 | - | 1.5 | - |
| c06_churn_not_in | - | 0.2 | 1.0 | - | 1.7 | - |
| c07_before_after | - | 0.2 | 1.1 | - | 1.5 | - |
| c08_scalar_share | - | 0.2 | 1.1 | - | 1.5 | - |
| c09_union_all | - | 0.1 | 1.0 | - | 1.7 | - |
| c10_day_region_grid | - | 0.2 | 1.1 | - | 1.5 | - |
| c11_star_month | - | 0.1 | 1.0 | - | 1.5 | - |
| c12_distinct | - | 0.2 | 1.1 | - | 1.5 | - |
| c13_id_range | - | 0.2 | 1.0 | - | 1.3 | - |
| c14_customer_history | - | 0.2 | 0.9 | - | 1.6 | - |

### Capacity: 32,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 4.8 |  |
| DuckDB | yes | 1.3 |  |
| IRDB | yes | 2.2 |  |
| RAMSQL | **no** | - | startup needs 19.44 GiB (20880912384 bytes) of memory, but this machine grants 14.27 GiB: 14.52 GiB available, 0.25 GiB kept for the OS. |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 3.1 | 4.8 | - | 0.1 | - |
| DuckDB | 1.3 | 1.3 | - | 0.7 | 0.7 |
| IRDB | 1.8 | 2.2 | - | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 5e2efc414850)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 5102c751601b)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key ede090e93841)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/50256256504 (key 2ec223e3d8c9)


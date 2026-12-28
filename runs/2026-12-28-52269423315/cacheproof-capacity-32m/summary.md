# Cache-proof comparison: Capacity: 32M sales rows on the given machine, 8 clients

**Valid evidence.**

32,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 750 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | not scored | 2.8 | 12.9 | not scored | 19.2 | not scored | - | - · 9306.1 · 1425.4 · - · 729.1 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | - | 0.2 | 0.9 | - | 1.4 | - |
| c02_store_pivot | - | 0.2 | 0.9 | - | 1.3 | - |
| c03_margin_top | - | 0.2 | 0.9 | - | 1.4 | - |
| c04_having_band | - | 0.2 | 1.0 | - | 1.4 | - |
| c05_nested_in | - | 0.2 | 0.9 | - | 1.4 | - |
| c06_churn_not_in | - | 0.2 | 1.0 | - | 1.3 | - |
| c07_before_after | - | 0.2 | 0.9 | - | 1.5 | - |
| c08_scalar_share | - | 0.2 | 1.0 | - | 1.1 | - |
| c09_union_all | - | 0.2 | 1.0 | - | 1.4 | - |
| c10_day_region_grid | - | 0.2 | 0.9 | - | 1.3 | - |
| c11_star_month | - | 0.2 | 1.0 | - | 1.1 | - |
| c12_distinct | - | 0.2 | 0.9 | - | 1.4 | - |
| c13_id_range | - | 0.2 | 0.9 | - | 1.4 | - |
| c14_customer_history | - | 0.1 | 0.9 | - | 1.4 | - |

### Capacity: 32,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| RAMSQL | **no** | - | startup needs 14.48 GiB (15548219392 bytes) of memory, but this machine grants 14.7 GiB: 14.32 GiB available, 0.25 GiB kept for the OS. |
| PostgreSQL | yes | 4.7 |  |
| DuckDB | yes | 0.8 |  |
| IRDB | yes | 2.2 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 3.1 | 4.7 | - | 0.1 | - |
| DuckDB | 0.7 | 0.8 | - | 0.7 | 0.7 |
| IRDB | 1.3 | 2.2 | - | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49245286829 (key 683fd5d7bc26)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key bf11c5d88589)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 23dc16956e4b)


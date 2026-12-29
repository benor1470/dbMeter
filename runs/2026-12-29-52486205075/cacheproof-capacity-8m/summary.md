# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 144.0 | 9.7 | 50.0 | not scored | 68.4 | not scored | **2.11×** | 174.1 · 3178.5 · 340.0 · - · 231.4 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 10.4 | 0.7 | 3.5 | - | 5.0 | - |
| c02_store_pivot | 10.6 | 0.7 | 3.8 | - | 5.0 | - |
| c03_margin_top | 10.5 | 0.7 | 3.7 | - | 4.9 | - |
| c04_having_band | 10.2 | 0.8 | 3.8 | - | 4.8 | - |
| c05_nested_in | 10.5 | 0.7 | 3.4 | - | 4.8 | - |
| c06_churn_not_in | 9.8 | 0.7 | 3.9 | - | 4.9 | - |
| c07_before_after | 10.1 | 0.8 | 3.8 | - | 4.7 | - |
| c08_scalar_share | 10.3 | 0.7 | 3.5 | - | 5.0 | - |
| c09_union_all | 10.6 | 0.8 | 3.7 | - | 4.8 | - |
| c10_day_region_grid | 10.5 | 0.7 | 3.3 | - | 4.8 | - |
| c11_star_month | 10.5 | 0.6 | 3.4 | - | 5.1 | - |
| c12_distinct | 9.9 | 0.6 | 3.5 | - | 4.5 | - |
| c13_id_range | 10.2 | 0.7 | 3.5 | - | 4.9 | - |
| c14_customer_history | 10.0 | 0.7 | 3.4 | - | 5.1 | - |

### Capacity: 8,000,000 sales rows on this machine (15.6 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| RAMSQL | yes | 1.7 |  |
| PostgreSQL | yes | 1.6 |  |
| DuckDB | yes | 0.5 |  |
| IRDB | yes | 1.7 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 1.5 | 1.7 | 1.6 | 0.1 | - |
| PostgreSQL | 1.3 | 1.6 | - | 0.1 | - |
| DuckDB | 0.5 | 0.5 | - | 0.4 | 0.2 |
| IRDB | 1.4 | 1.7 | - | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 922c13487d33)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 1038a40f932c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 15817c8184c5)


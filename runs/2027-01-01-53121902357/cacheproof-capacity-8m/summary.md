# Cache-proof comparison: Capacity: 8M sales rows on the given machine, 8 clients

**Valid evidence.**

8,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 3,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 134.7 | 12.3 | 38.0 | not scored | 55.4 | not scored | **2.43×** | 186.4 · 2457.6 · 462.8 · - · 290.8 · - |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 9.6 | 0.9 | 2.8 | - | 3.9 | - |
| c02_store_pivot | 9.8 | 1.0 | 2.8 | - | 4.1 | - |
| c03_margin_top | 9.6 | 0.9 | 2.7 | - | 3.8 | - |
| c04_having_band | 9.5 | 0.9 | 2.9 | - | 3.8 | - |
| c05_nested_in | 9.2 | 0.9 | 2.5 | - | 4.0 | - |
| c06_churn_not_in | 9.6 | 0.9 | 2.5 | - | 4.2 | - |
| c07_before_after | 9.8 | 0.9 | 2.4 | - | 3.9 | - |
| c08_scalar_share | 10.0 | 0.8 | 2.7 | - | 3.9 | - |
| c09_union_all | 9.2 | 0.9 | 2.9 | - | 3.5 | - |
| c10_day_region_grid | 9.5 | 0.8 | 2.8 | - | 3.8 | - |
| c11_star_month | 9.5 | 1.0 | 2.7 | - | 4.0 | - |
| c12_distinct | 9.1 | 0.8 | 2.8 | - | 3.8 | - |
| c13_id_range | 9.4 | 0.8 | 2.9 | - | 4.1 | - |
| c14_customer_history | 9.7 | 0.8 | 2.8 | - | 4.0 | - |

### Capacity: 8,000,000 sales rows on this machine (15.3 GB, 4 CPUs)

| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |
| --- | --- | ---: | --- |
| PostgreSQL | yes | 1.6 |  |
| DuckDB | yes | 0.7 |  |
| IRDB | yes | 1.3 |  |
| RAMSQL | yes | 3.2 |  |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 1.3 | 1.6 | - | 0.1 | - |
| DuckDB | 0.7 | 0.7 | - | 0.4 | 0.2 |
| IRDB | 0.9 | 1.3 | - | 0.1 | - |
| RAMSQL | 3.0 | 3.2 | 3.1 | 0.1 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49655229104 (key 5a999a45824e)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 8ffa1ebf7515)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 5b6e768207df)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/50256256504 (key f4a4f1c29bda)


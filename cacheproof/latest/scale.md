# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 317.4 | 15.7 | 102.7 | 39.8 | 123.3 | 131.8 | **2.57×** | 65.0 · 2080.8 · 170.0 · 389.1 · 145.4 · 121.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 22.4 | 1.1 | 7.4 | 3.0 | 8.9 | 9.4 |
| c02_store_pivot | 23.0 | 1.0 | 7.2 | 3.0 | 8.3 | 9.5 |
| c03_margin_top | 22.7 | 1.1 | 7.4 | 2.8 | 8.8 | 9.4 |
| c04_having_band | 23.1 | 1.2 | 7.2 | 2.7 | 8.7 | 9.2 |
| c05_nested_in | 22.2 | 1.0 | 7.4 | 2.8 | 8.5 | 9.1 |
| c06_churn_not_in | 22.7 | 1.1 | 7.0 | 2.9 | 8.7 | 9.3 |
| c07_before_after | 22.4 | 1.0 | 7.6 | 2.7 | 8.8 | 9.3 |
| c08_scalar_share | 22.7 | 1.0 | 7.1 | 2.7 | 8.9 | 8.9 |
| c09_union_all | 23.2 | 1.2 | 7.3 | 3.1 | 8.3 | 9.6 |
| c10_day_region_grid | 22.9 | 0.9 | 6.9 | 2.8 | 8.6 | 9.1 |
| c11_star_month | 23.1 | 1.1 | 7.2 | 3.0 | 8.7 | 9.3 |
| c12_distinct | 22.4 | 1.1 | 7.4 | 2.8 | 9.1 | 9.2 |
| c13_id_range | 22.3 | 1.2 | 7.4 | 2.8 | 8.9 | 9.1 |
| c14_customer_history | 22.3 | 1.0 | 7.3 | 2.8 | 9.0 | 9.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| DuckDB | 0.3 | 0.4 | - | 0.4 | 0.1 |
| ClickHouse | 0.5 | 1.1 | - | 0.5 | - |
| IRDB | 0.7 | 2.4 | - | 0.2 | - |
| IRDB, no subquery cache | 0.9 | 0.9 | - | 0.2 | - |
| RAMSQL | 1.7 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49131767604 (key 0295490a9038)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 8861a301885f)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 7c824a081059)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 3a85154d3936)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 79a59a3f3ff7)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 6d04714e410b)


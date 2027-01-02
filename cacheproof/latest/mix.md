# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 388.1 | 45.9 | 157.4 | 56.4 | 164.2 | 139.0 | **2.36×** | 11.4 · 56.8 · 9.6 · 32.5 · 25.9 · 22.3 |
| 8 | 725.6 | 101.3 | 235.4 | 80.8 | 251.2 | 234.6 | **2.89×** | 32.5 · 282.6 · 68.6 · 190.5 · 128.0 · 80.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 51.4 | 7.3 | 16.6 | 5.8 | 18.1 | 16.8 |
| c02_store_pivot | 53.1 | 7.3 | 16.4 | 6.0 | 17.7 | 17.3 |
| c03_margin_top | 51.7 | 7.0 | 17.0 | 5.7 | 18.3 | 16.7 |
| c04_having_band | 52.6 | 7.0 | 16.1 | 5.7 | 17.8 | 16.8 |
| c05_nested_in | 51.6 | 7.1 | 16.9 | 6.1 | 17.6 | 16.8 |
| c06_churn_not_in | 51.8 | 7.1 | 17.0 | 5.7 | 17.6 | 16.9 |
| c07_before_after | 52.2 | 7.2 | 16.9 | 5.7 | 17.7 | 16.7 |
| c08_scalar_share | 52.1 | 7.2 | 16.8 | 5.6 | 17.3 | 16.9 |
| c09_union_all | 53.5 | 7.1 | 17.3 | 5.8 | 17.5 | 17.2 |
| c10_day_region_grid | 53.2 | 6.7 | 17.4 | 5.7 | 17.9 | 16.5 |
| c11_star_month | 51.4 | 7.2 | 17.3 | 5.8 | 17.8 | 16.6 |
| c12_distinct | 51.6 | 6.9 | 16.6 | 6.1 | 17.9 | 16.0 |
| c13_id_range | 53.5 | 7.4 | 16.8 | 5.8 | 17.8 | 17.2 |
| c14_customer_history | 51.6 | 7.3 | 16.2 | 5.6 | 18.6 | 16.5 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| PostgreSQL | 46.0 | 57.9 |
| DuckDB | 149.2 | 10.1 |
| ClickHouse | 42.5 | 50.7 |
| IRDB | 32.1 | 282.6 |
| IRDB, no subquery cache | 35.5 | 219.1 |
| RAMSQL | 400.6 | 10.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.1 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.5 | - | 1.0 | - |
| IRDB | 0.5 | 6.4 | - | 0.3 | - |
| IRDB, no subquery cache | 0.5 | 0.5 | - | 0.3 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/50010901060 (key 609ca440500e)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 1dcc3fee3a01)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key bfc1f2fca00f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key a995613b0ce5)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 9e426633d519)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 0e5530958294)


# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,071.4 | 66.1 | 317.4 | 88.7 | 274.2 | 293.4 | **3.38×** | 19.2 · 446.5 · 50.7 · 170.0 · 149.5 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 76.7 | 5.0 | 22.3 | 5.9 | 19.6 | 21.0 |
| c02_store_pivot | 76.8 | 4.6 | 22.5 | 6.1 | 20.0 | 20.5 |
| c03_margin_top | 74.1 | 4.9 | 23.2 | 6.4 | 19.4 | 21.1 |
| c04_having_band | 74.8 | 4.7 | 22.5 | 6.1 | 19.0 | 20.8 |
| c05_nested_in | 78.3 | 4.5 | 22.5 | 6.2 | 19.6 | 20.8 |
| c06_churn_not_in | 77.5 | 4.5 | 22.1 | 6.4 | 19.8 | 20.3 |
| c07_before_after | 77.5 | 4.9 | 22.5 | 6.3 | 19.4 | 20.7 |
| c08_scalar_share | 75.2 | 4.8 | 22.5 | 6.4 | 19.4 | 20.3 |
| c09_union_all | 77.0 | 4.8 | 21.9 | 5.8 | 19.6 | 20.5 |
| c10_day_region_grid | 76.2 | 4.6 | 22.7 | 6.5 | 18.9 | 21.5 |
| c11_star_month | 77.4 | 4.6 | 22.8 | 6.3 | 19.0 | 20.5 |
| c12_distinct | 76.1 | 4.9 | 22.6 | 6.4 | 19.3 | 20.8 |
| c13_id_range | 76.8 | 4.9 | 22.3 | 6.2 | 19.8 | 19.8 |
| c14_customer_history | 75.8 | 4.7 | 23.2 | 6.2 | 18.9 | 20.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.4 | 0.7 | 0.4 | 0.3 | - |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.1 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.2 | - | 0.6 | - |
| IRDB | 0.3 | 4.3 | - | 0.3 | - |
| IRDB, no subquery cache | 0.2 | 0.5 | - | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 5a2acd3d7dca)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key bae67c6d6a9a)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key ee8d4a42883e)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 3290bde0a597)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 0ab5d0a56b81)


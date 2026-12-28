# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,023.4 | 75.7 | 300.7 | 87.3 | 262.9 | 266.4 | **3.40×** | 21.8 · 405.5 · 53.8 · 174.1 · 126.0 · 63.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 71.9 | 5.4 | 20.8 | 6.2 | 18.8 | 17.9 |
| c02_store_pivot | 75.5 | 5.2 | 20.9 | 6.5 | 18.2 | 19.1 |
| c03_margin_top | 72.9 | 5.2 | 21.3 | 6.4 | 18.6 | 19.6 |
| c04_having_band | 71.9 | 5.5 | 21.7 | 6.3 | 18.2 | 18.5 |
| c05_nested_in | 71.8 | 5.2 | 21.9 | 6.2 | 19.1 | 19.0 |
| c06_churn_not_in | 71.9 | 5.4 | 21.5 | 6.3 | 17.5 | 20.0 |
| c07_before_after | 71.8 | 4.9 | 21.2 | 6.1 | 18.5 | 19.8 |
| c08_scalar_share | 73.1 | 5.3 | 21.5 | 5.7 | 18.2 | 19.6 |
| c09_union_all | 73.8 | 5.6 | 21.3 | 6.2 | 18.6 | 18.2 |
| c10_day_region_grid | 72.7 | 5.2 | 21.0 | 6.1 | 18.2 | 18.4 |
| c11_star_month | 74.6 | 5.3 | 21.3 | 6.1 | 18.5 | 19.2 |
| c12_distinct | 74.1 | 5.4 | 21.7 | 6.3 | 18.7 | 18.4 |
| c13_id_range | 73.5 | 5.6 | 21.5 | 6.3 | 18.9 | 18.6 |
| c14_customer_history | 73.9 | 5.5 | 21.9 | 6.1 | 18.8 | 18.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.0 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.4 | - | 0.8 | - |
| IRDB | 0.7 | 4.0 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 5a2acd3d7dca)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key bae67c6d6a9a)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key ee8d4a42883e)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 3290bde0a597)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 0ab5d0a56b81)


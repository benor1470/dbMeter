# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 340.2 | 27.5 | 110.2 | 42.0 | 125.3 | 138.9 | **2.72×** | 57.9 · 1097.7 · 161.8 · 340.0 · 145.4 · 119.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 24.9 | 2.0 | 7.8 | 2.9 | 8.7 | 10.1 |
| c02_store_pivot | 24.8 | 2.0 | 7.5 | 2.9 | 8.6 | 9.6 |
| c03_margin_top | 23.8 | 1.9 | 7.6 | 2.8 | 9.0 | 10.1 |
| c04_having_band | 24.5 | 1.9 | 7.8 | 2.8 | 9.3 | 9.5 |
| c05_nested_in | 24.8 | 1.9 | 8.1 | 3.2 | 8.7 | 10.5 |
| c06_churn_not_in | 24.5 | 2.1 | 8.0 | 3.1 | 9.1 | 10.3 |
| c07_before_after | 25.3 | 2.0 | 7.8 | 3.2 | 8.6 | 9.4 |
| c08_scalar_share | 24.5 | 1.8 | 7.7 | 3.0 | 9.0 | 9.7 |
| c09_union_all | 24.5 | 2.1 | 7.9 | 3.0 | 9.1 | 9.6 |
| c10_day_region_grid | 25.1 | 2.0 | 8.2 | 2.8 | 9.2 | 9.9 |
| c11_star_month | 24.6 | 2.1 | 7.7 | 3.1 | 8.9 | 9.9 |
| c12_distinct | 24.3 | 1.9 | 7.9 | 2.9 | 9.2 | 10.2 |
| c13_id_range | 24.6 | 2.0 | 8.0 | 3.2 | 9.2 | 10.1 |
| c14_customer_history | 24.6 | 1.9 | 7.8 | 3.2 | 8.2 | 9.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 1.7 | 1.8 | 1.7 | 0.2 | - |
| PostgreSQL | 1.0 | 1.0 | - | 0.1 | - |
| DuckDB | 0.3 | 0.3 | - | 0.4 | 0.1 |
| ClickHouse | 0.6 | 1.1 | - | 0.5 | - |
| IRDB | 0.8 | 2.4 | - | 0.2 | - |
| IRDB, no subquery cache | 1.0 | 1.0 | - | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key fea1109ee011)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 101d05ecb7e8)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key e11d3d66b23f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 9b18b1791a0e)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key a299d077a930)


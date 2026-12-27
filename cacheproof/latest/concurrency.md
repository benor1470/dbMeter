# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,247.4 | 64.9 | 336.7 | 105.9 | 306.2 | 314.7 | **3.70×** | 43.5 · 1425.4 · 149.5 · 405.5 · 210.9 · 141.3 |
| 48 | 1,250.4 | 65.5 | 335.4 | 102.6 | 313.7 | 317.7 | **3.73×** | 85.0 · 2719.7 · 340.0 · 827.4 · 323.6 · 266.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 89.1 | 5.0 | 23.8 | 7.5 | 22.5 | 23.7 |
| c02_store_pivot | 88.1 | 4.6 | 24.1 | 7.6 | 22.5 | 21.6 |
| c03_margin_top | 87.3 | 4.7 | 24.1 | 7.0 | 22.0 | 23.5 |
| c04_having_band | 87.5 | 4.6 | 24.4 | 7.4 | 22.8 | 22.5 |
| c05_nested_in | 89.5 | 5.0 | 23.9 | 7.4 | 21.9 | 22.5 |
| c06_churn_not_in | 89.3 | 4.6 | 23.7 | 7.4 | 22.4 | 22.7 |
| c07_before_after | 89.4 | 4.5 | 24.1 | 7.0 | 22.6 | 22.3 |
| c08_scalar_share | 88.4 | 4.8 | 23.6 | 7.2 | 22.7 | 22.8 |
| c09_union_all | 87.4 | 4.6 | 23.5 | 7.4 | 22.2 | 22.1 |
| c10_day_region_grid | 87.1 | 4.6 | 24.2 | 7.6 | 23.1 | 22.6 |
| c11_star_month | 89.2 | 4.5 | 23.4 | 7.1 | 22.9 | 22.5 |
| c12_distinct | 87.6 | 4.5 | 24.5 | 7.4 | 22.5 | 22.8 |
| c13_id_range | 88.7 | 4.4 | 24.6 | 7.5 | 22.5 | 22.8 |
| c14_customer_history | 89.0 | 4.8 | 22.8 | 7.5 | 21.9 | 22.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 1.0 | - | 0.3 | - |
| DuckDB | -0.1 | 0.4 | - | 0.7 | 0.0 |
| ClickHouse | 0.3 | 2.6 | - | 1.2 | - |
| IRDB | 0.5 | 12.7 | - | 0.4 | - |
| IRDB, no subquery cache | 0.2 | 1.0 | - | 0.4 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key b4d047c36af5)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 0e15819d6bfb)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 2cf83df22560)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 9612d73fa977)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 7416ea372cb4)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535 (key 09f15f16ec12)


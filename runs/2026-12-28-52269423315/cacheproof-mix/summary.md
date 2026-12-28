# Cache-proof comparison: Mixed templates, 1 and 8 clients

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 678.9 | 32.3 | 146.4 | 51.6 | 154.9 | 134.6 | **4.38×** | 6.6 · 91.1 · 10.9 · 34.3 · 28.4 · 23.8 |
| 8 | 1,248.2 | 60.6 | 229.4 | 77.1 | 240.0 | 234.6 | **5.20×** | 23.8 · 487.4 · 70.7 · 198.7 · 128.0 · 80.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 88.3 | 4.2 | 16.6 | 5.8 | 17.1 | 16.3 |
| c02_store_pivot | 90.7 | 4.2 | 16.6 | 5.7 | 17.2 | 17.1 |
| c03_margin_top | 88.7 | 4.4 | 16.4 | 5.1 | 16.9 | 17.0 |
| c04_having_band | 89.3 | 4.2 | 16.2 | 5.5 | 17.0 | 17.1 |
| c05_nested_in | 89.4 | 4.3 | 16.2 | 5.7 | 16.9 | 16.7 |
| c06_churn_not_in | 88.1 | 4.4 | 16.1 | 5.7 | 17.4 | 16.5 |
| c07_before_after | 88.4 | 4.4 | 16.5 | 5.6 | 16.8 | 17.3 |
| c08_scalar_share | 89.0 | 4.1 | 16.3 | 5.6 | 17.8 | 16.6 |
| c09_union_all | 89.6 | 4.3 | 15.9 | 5.5 | 17.6 | 16.9 |
| c10_day_region_grid | 87.6 | 4.5 | 16.1 | 5.3 | 17.0 | 16.1 |
| c11_star_month | 90.1 | 4.7 | 17.0 | 5.5 | 17.2 | 16.7 |
| c12_distinct | 88.6 | 4.3 | 16.4 | 5.4 | 17.0 | 17.1 |
| c13_id_range | 89.5 | 4.3 | 16.0 | 5.3 | 17.6 | 16.5 |
| c14_customer_history | 89.2 | 4.6 | 16.1 | 5.8 | 17.6 | 16.8 |

### First seconds after loading (1 client, nothing warmed up, before the checks)

| Engine | q/s | p99 ms |
| --- | ---: | ---: |
| RAMSQL | 587.9 | 7.5 |
| PostgreSQL | 30.8 | 89.1 |
| DuckDB | 154.6 | 9.9 |
| ClickHouse | 45.5 | 46.6 |
| IRDB | 27.1 | 299.0 |
| IRDB, no subquery cache | 29.6 | 331.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.6 | 0.9 | 0.7 | 0.3 | - |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.4 | - | 0.9 | - |
| IRDB | 0.4 | 6.1 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key e6c2a58f1e68)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 2208af398bd0)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 68c242e45cea)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key be722090c8b1)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 8338fd385894)


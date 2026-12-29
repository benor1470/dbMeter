# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 898.0 | 68.2 | 342.5 | 109.3 | 303.3 | 312.7 | **2.62×** | 76.8 · 1327.1 · 145.4 · 397.3 · 219.1 · 141.3 |
| 48 | 902.2 | 69.2 | 338.4 | 106.1 | 322.8 | 321.6 | **2.67×** | 157.7 · 2523.1 · 331.8 · 794.6 · 331.8 · 256.0 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 65.6 | 5.0 | 25.1 | 7.5 | 21.9 | 23.0 |
| c02_store_pivot | 64.1 | 5.1 | 23.7 | 7.3 | 23.7 | 23.4 |
| c03_margin_top | 64.7 | 5.0 | 24.1 | 7.7 | 22.5 | 23.4 |
| c04_having_band | 64.0 | 5.0 | 24.4 | 7.6 | 23.1 | 22.6 |
| c05_nested_in | 63.5 | 4.6 | 24.8 | 8.0 | 23.1 | 23.2 |
| c06_churn_not_in | 64.6 | 4.9 | 24.6 | 7.4 | 22.5 | 22.8 |
| c07_before_after | 64.4 | 5.1 | 24.0 | 7.7 | 22.9 | 23.4 |
| c08_scalar_share | 64.3 | 5.1 | 24.2 | 7.5 | 23.0 | 22.5 |
| c09_union_all | 64.5 | 5.1 | 24.2 | 7.7 | 22.8 | 22.6 |
| c10_day_region_grid | 64.6 | 5.0 | 24.3 | 7.7 | 23.6 | 23.5 |
| c11_star_month | 65.2 | 4.8 | 25.4 | 7.5 | 23.3 | 23.3 |
| c12_distinct | 65.2 | 5.1 | 23.3 | 7.6 | 22.9 | 23.0 |
| c13_id_range | 63.6 | 5.0 | 23.8 | 7.7 | 22.3 | 23.1 |
| c14_customer_history | 65.0 | 5.0 | 23.9 | 7.2 | 23.4 | 22.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.3 | 0.8 | 0.5 | 0.4 | - |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| DuckDB | -0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| IRDB | 0.3 | 12.8 | - | 0.4 | - |
| IRDB, no subquery cache | -0.4 | 0.1 | - | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52364085071 (key 16cccbdaa97f)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 924c1e41bf07)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 4bf051159163)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 4ea6cfda9a89)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 0a5a5a08a97c)


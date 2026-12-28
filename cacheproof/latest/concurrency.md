# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,435.9 | 78.9 | 250.1 | 78.3 | 260.0 | 253.9 | **5.52×** | 44.5 · 1130.5 · 190.5 · 532.5 · 235.5 · 174.1 |
| 48 | 1,442.8 | 78.8 | 250.4 | 76.3 | 265.9 | 261.1 | **5.43×** | 74.8 · 2261.0 · 413.7 · 1065.0 · 364.5 · 340.0 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 101.2 | 5.6 | 17.4 | 5.5 | 18.6 | 18.4 |
| c02_store_pivot | 105.2 | 5.9 | 18.1 | 5.3 | 18.5 | 18.7 |
| c03_margin_top | 102.3 | 5.6 | 17.9 | 5.5 | 18.6 | 18.8 |
| c04_having_band | 102.7 | 5.6 | 18.0 | 5.6 | 18.6 | 18.2 |
| c05_nested_in | 102.6 | 5.5 | 18.2 | 5.8 | 18.7 | 18.4 |
| c06_churn_not_in | 102.5 | 5.7 | 18.1 | 5.4 | 18.7 | 19.2 |
| c07_before_after | 103.6 | 5.7 | 17.2 | 5.7 | 19.2 | 18.2 |
| c08_scalar_share | 102.6 | 5.5 | 17.9 | 5.6 | 19.1 | 18.3 |
| c09_union_all | 103.4 | 5.5 | 18.1 | 5.6 | 19.1 | 18.6 |
| c10_day_region_grid | 102.8 | 5.3 | 17.7 | 5.7 | 18.8 | 18.4 |
| c11_star_month | 102.8 | 5.7 | 18.7 | 5.6 | 19.9 | 18.3 |
| c12_distinct | 104.2 | 5.7 | 17.7 | 5.2 | 18.6 | 18.9 |
| c13_id_range | 102.7 | 5.5 | 17.4 | 5.3 | 18.9 | 18.7 |
| c14_customer_history | 101.0 | 5.7 | 18.1 | 5.4 | 19.3 | 19.0 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.5 | - |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| DuckDB | 0.1 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.2 | - | 0.9 | - |
| IRDB | 0.3 | 10.6 | - | 0.4 | - |
| IRDB, no subquery cache | 0.4 | 1.1 | - | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 16cccbdaa97f)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 924c1e41bf07)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 4bf051159163)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 4ea6cfda9a89)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key 0a5a5a08a97c)


# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 236.6 | 17.9 | 75.4 | 29.4 | 99.2 | 105.9 | **2.38×** | 82.9 · 1851.4 · 235.5 · 495.6 · 174.1 · 157.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 16.4 | 1.2 | 5.3 | 1.9 | 7.3 | 7.3 |
| c02_store_pivot | 16.9 | 1.4 | 5.5 | 2.1 | 7.4 | 7.3 |
| c03_margin_top | 16.9 | 1.3 | 5.4 | 2.1 | 7.0 | 7.4 |
| c04_having_band | 16.8 | 1.3 | 5.4 | 2.0 | 7.2 | 7.3 |
| c05_nested_in | 16.4 | 1.3 | 5.1 | 2.3 | 6.8 | 7.1 |
| c06_churn_not_in | 17.1 | 1.3 | 5.6 | 2.0 | 7.2 | 7.9 |
| c07_before_after | 17.5 | 1.2 | 5.4 | 2.2 | 6.9 | 7.2 |
| c08_scalar_share | 16.5 | 1.2 | 5.4 | 1.9 | 7.0 | 7.3 |
| c09_union_all | 16.5 | 1.1 | 5.3 | 2.1 | 6.5 | 7.1 |
| c10_day_region_grid | 16.7 | 1.4 | 5.5 | 1.8 | 6.8 | 7.5 |
| c11_star_month | 17.8 | 1.2 | 5.9 | 2.0 | 6.8 | 7.3 |
| c12_distinct | 16.6 | 1.3 | 5.3 | 2.2 | 7.3 | 7.4 |
| c13_id_range | 17.4 | 1.3 | 5.4 | 1.9 | 6.3 | 7.5 |
| c14_customer_history | 16.5 | 1.2 | 5.2 | 2.2 | 7.2 | 7.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.7 | 1.0 | 1.0 | 0.2 | - |
| PostgreSQL | 0.7 | 0.9 | - | 0.1 | - |
| DuckDB | 0.3 | 0.3 | - | 0.3 | 0.1 |
| ClickHouse | 0.6 | 0.9 | - | 0.4 | - |
| IRDB | 0.8 | 1.8 | - | 0.2 | - |
| IRDB, no subquery cache | 0.8 | 0.8 | - | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 4cdd49ca9846)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 101d05ecb7e8)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key e11d3d66b23f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key 9b18b1791a0e)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/52402989849 (key a299d077a930)


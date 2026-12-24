# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,391.7 | 84.3 | 415.1 | 117.1 | 230.8 | 373.1 | **3.35×** | 16.3 · 348.2 · 39.4 · 137.2 · 115.7 · 51.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 100.4 | 6.7 | 30.1 | 8.6 | 16.6 | 26.0 |
| c02_store_pivot | 98.9 | 6.1 | 30.2 | 8.1 | 16.9 | 26.5 |
| c03_margin_top | 99.6 | 6.2 | 29.5 | 8.4 | 16.6 | 26.9 |
| c04_having_band | 99.5 | 6.0 | 29.3 | 8.1 | 15.8 | 26.8 |
| c05_nested_in | 98.0 | 6.3 | 29.0 | 8.7 | 16.6 | 27.1 |
| c06_churn_not_in | 100.6 | 6.2 | 30.1 | 8.2 | 16.1 | 26.6 |
| c07_before_after | 99.5 | 6.2 | 29.9 | 8.7 | 16.2 | 26.9 |
| c08_scalar_share | 99.9 | 5.6 | 29.3 | 9.0 | 16.7 | 26.3 |
| c09_union_all | 98.7 | 6.1 | 29.5 | 8.6 | 16.3 | 26.2 |
| c10_day_region_grid | 99.8 | 5.9 | 30.1 | 8.6 | 17.1 | 26.4 |
| c11_star_month | 101.2 | 6.3 | 29.7 | 8.4 | 15.6 | 27.3 |
| c12_distinct | 99.0 | 6.1 | 28.8 | 8.3 | 16.0 | 26.5 |
| c13_id_range | 100.1 | 6.3 | 29.9 | 8.1 | 17.1 | 27.2 |
| c14_customer_history | 99.1 | 6.0 | 30.0 | 8.3 | 16.7 | 26.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| DuckDB | 0.0 | 0.2 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.7 | - | 1.0 | - |
| IRDB | 0.3 | 3.6 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.4 | - | 0.3 | - |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 74525baa892c)
- DuckDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 52bb04498701)
- ClickHouse: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key cbfe592eef4c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49349126920 (key 3cdae157b454)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 5cf7075d2939)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key dad1c4164303)


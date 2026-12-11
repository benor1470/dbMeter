# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,220.1 | 78.6 | 384.0 | 112.5 | 325.6 | 339.6 | **3.18×** | 18.2 · 380.9 · 40.4 · 145.4 · 178.2 · 53.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 86.3 | 5.7 | 28.2 | 8.4 | 22.8 | 24.5 |
| c02_store_pivot | 86.4 | 5.7 | 28.3 | 8.0 | 23.8 | 24.4 |
| c03_margin_top | 88.4 | 5.8 | 26.4 | 7.4 | 23.1 | 23.7 |
| c04_having_band | 85.4 | 5.4 | 28.1 | 8.3 | 23.1 | 24.1 |
| c05_nested_in | 84.7 | 5.5 | 28.1 | 8.0 | 23.6 | 25.5 |
| c06_churn_not_in | 89.1 | 5.1 | 27.5 | 7.8 | 23.3 | 24.4 |
| c07_before_after | 87.6 | 5.9 | 27.5 | 8.0 | 23.2 | 24.0 |
| c08_scalar_share | 87.2 | 5.5 | 26.9 | 7.9 | 23.6 | 24.0 |
| c09_union_all | 86.3 | 5.5 | 28.1 | 8.4 | 22.4 | 24.1 |
| c10_day_region_grid | 88.1 | 5.6 | 28.1 | 8.1 | 24.1 | 24.8 |
| c11_star_month | 86.5 | 5.8 | 27.4 | 7.9 | 23.3 | 24.3 |
| c12_distinct | 85.8 | 5.5 | 27.5 | 8.3 | 23.0 | 24.6 |
| c13_id_range | 87.8 | 5.5 | 28.1 | 7.9 | 23.7 | 24.3 |
| c14_customer_history | 88.4 | 6.0 | 27.1 | 8.2 | 23.4 | 24.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 5.0 | - | 0.3 | - |
| IRDB, no subquery cache | -4.2 | -4.0 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.3 | - | 0.6 | - |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


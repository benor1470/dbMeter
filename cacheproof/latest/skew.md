# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,662.4 | 80.0 | 399.9 | 119.9 | 307.8 | 332.7 | **4.16×** | 12.4 · 372.7 · 41.5 · 133.1 · 219.1 · 54.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 120.9 | 5.7 | 29.2 | 8.5 | 22.1 | 24.4 |
| c02_store_pivot | 116.6 | 5.6 | 28.6 | 8.2 | 22.3 | 23.8 |
| c03_margin_top | 119.0 | 5.7 | 28.2 | 8.7 | 22.0 | 22.8 |
| c04_having_band | 121.1 | 5.6 | 28.9 | 8.8 | 21.9 | 23.7 |
| c05_nested_in | 119.7 | 5.7 | 28.5 | 8.5 | 21.8 | 24.3 |
| c06_churn_not_in | 120.0 | 6.0 | 28.2 | 8.5 | 21.3 | 23.4 |
| c07_before_after | 117.5 | 5.8 | 29.2 | 8.5 | 22.7 | 24.0 |
| c08_scalar_share | 118.6 | 5.7 | 28.6 | 8.3 | 22.0 | 23.5 |
| c09_union_all | 117.5 | 5.9 | 29.2 | 9.0 | 22.0 | 24.1 |
| c10_day_region_grid | 118.3 | 5.7 | 28.3 | 8.4 | 22.1 | 23.1 |
| c11_star_month | 118.0 | 5.5 | 28.9 | 8.0 | 22.7 | 23.7 |
| c12_distinct | 118.1 | 5.4 | 28.4 | 8.5 | 22.0 | 23.1 |
| c13_id_range | 118.4 | 5.8 | 28.2 | 8.7 | 22.8 | 24.1 |
| c14_customer_history | 118.9 | 5.6 | 29.1 | 8.9 | 21.7 | 23.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.3 | 4.4 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |
| DuckDB | 0.0 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.5 | 1.3 | - | 0.6 | - |
| RAMSQL | 0.4 | 0.8 | 0.4 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


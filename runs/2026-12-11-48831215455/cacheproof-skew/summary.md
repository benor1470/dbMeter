# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 879.8 | 66.8 | 246.0 | 71.6 | 234.1 | 228.4 | **3.58×** | 24.8 · 438.3 · 65.0 · 206.8 · 128.0 · 72.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 63.9 | 4.5 | 17.2 | 4.7 | 17.0 | 16.3 |
| c02_store_pivot | 62.3 | 4.7 | 17.9 | 4.9 | 16.2 | 16.0 |
| c03_margin_top | 62.2 | 4.8 | 17.3 | 5.1 | 17.0 | 16.3 |
| c04_having_band | 62.8 | 4.6 | 17.4 | 5.1 | 16.4 | 14.8 |
| c05_nested_in | 63.2 | 4.8 | 17.8 | 4.6 | 16.3 | 16.5 |
| c06_churn_not_in | 61.8 | 4.6 | 17.8 | 5.2 | 16.5 | 15.7 |
| c07_before_after | 61.7 | 4.7 | 18.4 | 5.3 | 15.8 | 15.6 |
| c08_scalar_share | 62.3 | 4.6 | 17.5 | 5.1 | 16.9 | 16.3 |
| c09_union_all | 63.1 | 4.8 | 16.8 | 5.1 | 16.7 | 16.8 |
| c10_day_region_grid | 63.8 | 4.7 | 17.5 | 5.2 | 16.9 | 16.0 |
| c11_star_month | 63.7 | 4.5 | 17.9 | 5.0 | 16.0 | 16.7 |
| c12_distinct | 62.2 | 4.8 | 18.1 | 5.2 | 16.9 | 15.3 |
| c13_id_range | 63.0 | 4.9 | 17.4 | 4.9 | 16.7 | 16.2 |
| c14_customer_history | 61.9 | 5.0 | 18.2 | 5.3 | 16.5 | 16.0 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 3.7 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.5 | - | 0.3 | - |
| DuckDB | 0.0 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.3 | - | 0.8 | - |
| RAMSQL | 0.5 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


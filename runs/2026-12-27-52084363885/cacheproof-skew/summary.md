# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,330.2 | 91.8 | 357.2 | 104.1 | 282.1 | 286.6 | **3.72×** | 15.7 · 315.4 · 44.5 · 145.4 · 126.0 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 95.2 | 6.8 | 25.8 | 7.2 | 20.4 | 20.0 |
| c02_store_pivot | 95.4 | 6.2 | 25.0 | 7.8 | 19.8 | 21.4 |
| c03_margin_top | 96.8 | 6.6 | 26.0 | 7.2 | 20.6 | 20.2 |
| c04_having_band | 92.7 | 6.7 | 24.8 | 7.5 | 21.3 | 20.2 |
| c05_nested_in | 95.3 | 6.7 | 24.8 | 7.5 | 20.3 | 21.3 |
| c06_churn_not_in | 95.5 | 6.5 | 25.3 | 7.4 | 21.0 | 20.6 |
| c07_before_after | 94.0 | 6.4 | 25.2 | 7.5 | 20.3 | 20.6 |
| c08_scalar_share | 94.5 | 6.6 | 25.5 | 7.4 | 19.6 | 20.8 |
| c09_union_all | 94.8 | 6.5 | 25.9 | 7.5 | 20.6 | 20.4 |
| c10_day_region_grid | 93.3 | 6.6 | 25.7 | 7.3 | 20.5 | 20.7 |
| c11_star_month | 94.6 | 6.5 | 25.1 | 7.3 | 20.2 | 20.8 |
| c12_distinct | 94.7 | 6.6 | 25.2 | 7.2 | 20.0 | 20.2 |
| c13_id_range | 95.3 | 6.5 | 25.2 | 7.5 | 20.2 | 20.1 |
| c14_customer_history | 93.2 | 6.5 | 26.3 | 7.4 | 20.0 | 20.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.3 | 4.3 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.8 | - | 1.1 | - |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


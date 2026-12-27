# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,224.4 | 81.8 | 372.1 | 111.1 | 332.2 | 328.2 | **3.29×** | 17.2 · 364.5 · 42.5 · 141.3 · 198.7 · 55.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 87.4 | 6.0 | 27.5 | 8.3 | 23.9 | 23.6 |
| c02_store_pivot | 88.1 | 6.0 | 26.6 | 8.0 | 23.3 | 24.3 |
| c03_margin_top | 86.7 | 6.0 | 26.6 | 7.8 | 23.0 | 22.9 |
| c04_having_band | 86.5 | 5.9 | 26.1 | 8.2 | 23.9 | 23.9 |
| c05_nested_in | 87.5 | 5.6 | 26.6 | 7.8 | 23.6 | 23.9 |
| c06_churn_not_in | 87.7 | 5.6 | 26.7 | 8.1 | 23.0 | 23.2 |
| c07_before_after | 87.0 | 5.9 | 26.6 | 7.9 | 24.1 | 23.0 |
| c08_scalar_share | 86.1 | 5.9 | 26.7 | 7.4 | 24.4 | 23.3 |
| c09_union_all | 87.2 | 5.7 | 26.5 | 7.7 | 23.0 | 23.8 |
| c10_day_region_grid | 87.7 | 5.5 | 26.6 | 7.7 | 23.0 | 24.4 |
| c11_star_month | 88.1 | 5.6 | 26.5 | 7.9 | 23.7 | 23.6 |
| c12_distinct | 87.1 | 5.9 | 26.4 | 7.9 | 23.6 | 23.5 |
| c13_id_range | 84.9 | 5.8 | 26.3 | 8.0 | 23.5 | 22.6 |
| c14_customer_history | 87.0 | 5.9 | 26.5 | 8.4 | 23.4 | 23.7 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 4.9 | - | 0.3 | - |
| IRDB, no subquery cache | 0.3 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.3 | - | 0.6 | - |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


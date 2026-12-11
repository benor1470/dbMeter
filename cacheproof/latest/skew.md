# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,008.1 | 67.2 | 252.6 | 73.9 | 242.2 | 232.2 | **3.99×** | 22.3 · 446.5 · 62.0 · 198.7 · 123.9 · 72.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 72.4 | 4.9 | 18.1 | 5.1 | 17.3 | 15.7 |
| c02_store_pivot | 73.1 | 4.5 | 18.2 | 5.1 | 17.0 | 17.1 |
| c03_margin_top | 72.7 | 4.9 | 18.3 | 5.0 | 16.2 | 16.7 |
| c04_having_band | 71.2 | 4.6 | 18.0 | 5.4 | 18.1 | 16.4 |
| c05_nested_in | 71.1 | 4.9 | 18.2 | 5.3 | 16.9 | 16.6 |
| c06_churn_not_in | 71.3 | 4.7 | 18.1 | 5.5 | 16.7 | 16.1 |
| c07_before_after | 72.1 | 4.9 | 17.8 | 5.2 | 17.2 | 16.1 |
| c08_scalar_share | 72.4 | 4.6 | 18.0 | 5.0 | 16.7 | 16.3 |
| c09_union_all | 71.5 | 4.7 | 17.6 | 5.2 | 17.0 | 16.1 |
| c10_day_region_grid | 71.7 | 4.5 | 18.4 | 5.4 | 17.1 | 16.2 |
| c11_star_month | 72.4 | 4.7 | 18.2 | 5.1 | 17.2 | 17.4 |
| c12_distinct | 71.1 | 4.9 | 18.1 | 5.5 | 16.3 | 16.4 |
| c13_id_range | 72.8 | 4.7 | 18.5 | 5.0 | 17.7 | 16.1 |
| c14_customer_history | 70.9 | 4.7 | 17.7 | 5.3 | 17.0 | 16.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 3.8 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.3 | - | 0.8 | - |
| RAMSQL | 0.5 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


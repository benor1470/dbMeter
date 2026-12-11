# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,319.2 | 90.0 | 369.1 | 106.3 | 279.7 | 303.0 | **3.57×** | 17.2 · 323.6 · 43.5 · 145.4 · 157.7 · 56.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 94.3 | 6.6 | 26.5 | 7.0 | 20.1 | 22.4 |
| c02_store_pivot | 95.7 | 6.4 | 26.8 | 8.1 | 19.6 | 21.5 |
| c03_margin_top | 93.1 | 6.7 | 26.5 | 7.9 | 19.5 | 21.9 |
| c04_having_band | 96.6 | 6.6 | 25.6 | 7.3 | 19.4 | 21.2 |
| c05_nested_in | 96.5 | 6.4 | 26.0 | 7.8 | 19.5 | 21.6 |
| c06_churn_not_in | 93.1 | 6.7 | 26.6 | 8.0 | 19.4 | 21.4 |
| c07_before_after | 92.9 | 6.6 | 26.1 | 7.7 | 20.1 | 21.6 |
| c08_scalar_share | 94.0 | 6.5 | 25.7 | 7.6 | 19.9 | 21.9 |
| c09_union_all | 93.4 | 6.3 | 26.9 | 7.5 | 20.3 | 22.5 |
| c10_day_region_grid | 94.9 | 6.0 | 26.2 | 7.6 | 20.3 | 21.3 |
| c11_star_month | 92.0 | 6.8 | 25.9 | 7.7 | 19.3 | 20.4 |
| c12_distinct | 92.7 | 6.7 | 26.6 | 7.6 | 20.8 | 21.3 |
| c13_id_range | 94.7 | 6.6 | 26.6 | 7.9 | 19.8 | 21.7 |
| c14_customer_history | 94.7 | 6.7 | 26.3 | 7.9 | 20.5 | 21.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 4.5 | - | 0.3 | - |
| IRDB, no subquery cache | 0.1 | 0.3 | - | 0.3 | - |
| DuckDB | 0.1 | 0.4 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.8 | - | 1.2 | - |
| RAMSQL | 0.5 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


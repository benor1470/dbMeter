# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,487.0 | 73.9 | 370.1 | 108.2 | 312.4 | 324.5 | **4.02×** | 14.0 · 405.5 · 42.5 · 149.5 · 137.2 · 55.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 106.5 | 5.3 | 27.0 | 7.9 | 22.3 | 22.3 |
| c02_store_pivot | 106.9 | 5.2 | 26.5 | 8.0 | 22.1 | 23.0 |
| c03_margin_top | 107.3 | 5.5 | 26.6 | 7.6 | 21.9 | 23.4 |
| c04_having_band | 105.2 | 5.4 | 26.1 | 7.3 | 22.1 | 23.2 |
| c05_nested_in | 104.2 | 4.9 | 27.1 | 8.3 | 21.4 | 23.0 |
| c06_churn_not_in | 106.3 | 5.3 | 25.8 | 7.8 | 22.6 | 22.3 |
| c07_before_after | 108.1 | 5.6 | 27.5 | 7.8 | 21.9 | 23.1 |
| c08_scalar_share | 105.3 | 5.3 | 25.2 | 7.8 | 22.0 | 23.2 |
| c09_union_all | 105.8 | 5.3 | 27.1 | 7.5 | 21.8 | 23.3 |
| c10_day_region_grid | 106.2 | 5.1 | 26.4 | 8.1 | 22.6 | 23.5 |
| c11_star_month | 107.7 | 5.2 | 26.8 | 7.3 | 22.0 | 23.6 |
| c12_distinct | 107.9 | 5.5 | 26.5 | 7.2 | 22.7 | 22.8 |
| c13_id_range | 104.9 | 5.4 | 26.1 | 7.6 | 22.9 | 22.8 |
| c14_customer_history | 104.8 | 5.2 | 26.4 | 7.5 | 22.1 | 23.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 4.4 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.5 | 1.8 | - | 1.2 | - |
| RAMSQL | 0.4 | 0.7 | 0.4 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,279.9 | 96.9 | 366.2 | 106.2 | 287.9 | 304.9 | **3.50×** | 14.5 · 299.0 · 44.5 · 145.4 · 105.5 · 55.8 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.7 | 7.1 | 26.3 | 7.5 | 21.0 | 22.0 |
| c02_store_pivot | 90.7 | 6.6 | 26.3 | 7.6 | 20.7 | 21.2 |
| c03_margin_top | 92.2 | 6.8 | 25.7 | 7.5 | 20.1 | 21.8 |
| c04_having_band | 91.7 | 6.6 | 25.9 | 7.4 | 21.4 | 21.9 |
| c05_nested_in | 90.6 | 7.2 | 25.8 | 7.6 | 20.8 | 21.2 |
| c06_churn_not_in | 93.0 | 7.0 | 25.4 | 7.4 | 20.0 | 21.1 |
| c07_before_after | 92.6 | 6.8 | 26.8 | 7.5 | 20.6 | 21.7 |
| c08_scalar_share | 90.5 | 6.8 | 26.9 | 7.5 | 20.5 | 21.0 |
| c09_union_all | 90.9 | 7.3 | 25.9 | 7.1 | 21.0 | 21.8 |
| c10_day_region_grid | 90.7 | 7.3 | 26.1 | 7.9 | 21.2 | 21.8 |
| c11_star_month | 92.3 | 7.0 | 26.1 | 7.2 | 21.4 | 22.1 |
| c12_distinct | 90.2 | 7.4 | 26.1 | 7.4 | 20.1 | 21.4 |
| c13_id_range | 92.2 | 7.1 | 25.7 | 7.5 | 20.5 | 21.7 |
| c14_customer_history | 92.6 | 6.9 | 25.8 | 7.9 | 20.8 | 21.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 4.6 | - | 0.3 | - |
| IRDB, no subquery cache | -0.0 | 0.2 | - | 0.3 | - |
| DuckDB | 0.0 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.6 | - | 1.0 | - |
| RAMSQL | 0.5 | 0.8 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


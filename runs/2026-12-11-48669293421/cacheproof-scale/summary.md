# Cache-proof comparison: Four times the data (4M sales rows), 8 clients

**Valid evidence.**

4,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 6,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 234.9 | 18.5 | 76.3 | 30.1 | 99.6 | 107.5 | **2.36×** | 95.2 · 1785.9 · 227.3 · 487.4 · 178.2 · 157.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 17.3 | 1.3 | 5.3 | 2.3 | 6.9 | 7.7 |
| c02_store_pivot | 17.1 | 1.3 | 5.3 | 2.1 | 6.8 | 7.7 |
| c03_margin_top | 16.7 | 1.2 | 5.4 | 2.1 | 6.5 | 7.1 |
| c04_having_band | 16.4 | 1.2 | 5.4 | 2.1 | 6.9 | 7.2 |
| c05_nested_in | 16.5 | 1.3 | 5.2 | 2.0 | 7.3 | 6.8 |
| c06_churn_not_in | 16.8 | 1.3 | 5.4 | 1.8 | 7.1 | 7.4 |
| c07_before_after | 15.8 | 1.3 | 5.5 | 1.8 | 7.2 | 7.6 |
| c08_scalar_share | 17.1 | 1.2 | 5.6 | 2.1 | 6.7 | 7.7 |
| c09_union_all | 16.1 | 1.2 | 5.5 | 2.2 | 7.3 | 7.8 |
| c10_day_region_grid | 16.2 | 1.3 | 5.7 | 2.1 | 7.1 | 7.2 |
| c11_star_month | 16.6 | 1.2 | 5.3 | 2.0 | 7.2 | 7.3 |
| c12_distinct | 17.5 | 1.3 | 5.5 | 2.1 | 6.8 | 7.9 |
| c13_id_range | 17.5 | 1.3 | 5.5 | 1.9 | 7.3 | 7.8 |
| c14_customer_history | 16.3 | 1.4 | 5.5 | 2.2 | 6.7 | 7.5 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.8 | 0.9 | - | 0.1 | - |
| IRDB | 0.7 | 2.0 | - | 0.2 | - |
| IRDB, no subquery cache | 0.5 | 0.6 | - | 0.2 | - |
| DuckDB | 0.3 | 0.4 | - | 0.3 | 0.1 |
| ClickHouse | 0.6 | 0.9 | - | 0.4 | - |
| RAMSQL | 1.6 | 1.9 | 1.7 | 0.2 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


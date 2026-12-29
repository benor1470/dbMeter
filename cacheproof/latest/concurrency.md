# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,321.9 | 94.6 | 342.5 | 109.3 | 303.3 | 312.7 | **3.86×** | 52.7 · 958.5 · 145.4 · 397.3 · 219.1 · 141.3 |
| 48 | 1,313.8 | 93.0 | 338.4 | 106.1 | 322.8 | 321.6 | **3.88×** | 82.9 · 1949.7 · 331.8 · 794.6 · 331.8 · 256.0 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 93.1 | 6.8 | 25.1 | 7.5 | 21.9 | 23.0 |
| c02_store_pivot | 94.0 | 6.8 | 23.7 | 7.3 | 23.7 | 23.4 |
| c03_margin_top | 93.6 | 7.1 | 24.1 | 7.7 | 22.5 | 23.4 |
| c04_having_band | 94.2 | 6.4 | 24.4 | 7.6 | 23.1 | 22.6 |
| c05_nested_in | 93.3 | 6.5 | 24.8 | 8.0 | 23.1 | 23.2 |
| c06_churn_not_in | 93.4 | 6.5 | 24.6 | 7.4 | 22.5 | 22.8 |
| c07_before_after | 92.7 | 6.9 | 24.0 | 7.7 | 22.9 | 23.4 |
| c08_scalar_share | 94.8 | 6.8 | 24.2 | 7.5 | 23.0 | 22.5 |
| c09_union_all | 93.2 | 6.5 | 24.2 | 7.7 | 22.8 | 22.6 |
| c10_day_region_grid | 92.4 | 7.1 | 24.3 | 7.7 | 23.6 | 23.5 |
| c11_star_month | 94.6 | 6.9 | 25.4 | 7.5 | 23.3 | 23.3 |
| c12_distinct | 93.8 | 6.8 | 23.3 | 7.6 | 22.9 | 23.0 |
| c13_id_range | 96.3 | 6.9 | 23.8 | 7.7 | 22.3 | 23.1 |
| c14_customer_history | 91.6 | 6.9 | 23.9 | 7.2 | 23.4 | 22.4 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.3 | 12.8 | - | 0.4 | - |
| IRDB, no subquery cache | -0.4 | 0.1 | - | 0.4 | - |
| DuckDB | -0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| RAMSQL | 0.4 | 0.8 | 0.5 | 0.5 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


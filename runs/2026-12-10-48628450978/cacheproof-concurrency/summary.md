# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,259.6 | 91.8 | 340.9 | 104.1 | 302.0 | 305.0 | **3.70×** | 38.4 · 958.5 · 145.4 · 421.9 · 219.1 · 145.4 |
| 48 | 1,248.9 | 90.8 | 338.9 | 99.2 | 310.8 | 317.6 | **3.69×** | 74.8 · 1982.5 · 340.0 · 860.2 · 315.4 · 266.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 89.2 | 6.8 | 24.4 | 6.9 | 22.2 | 22.4 |
| c02_store_pivot | 90.2 | 6.4 | 24.7 | 6.6 | 22.8 | 22.3 |
| c03_margin_top | 88.9 | 6.6 | 23.9 | 7.1 | 22.1 | 22.6 |
| c04_having_band | 88.8 | 6.4 | 24.7 | 6.9 | 22.2 | 22.1 |
| c05_nested_in | 89.4 | 6.4 | 24.8 | 6.9 | 22.9 | 22.2 |
| c06_churn_not_in | 89.9 | 6.6 | 24.4 | 6.8 | 22.8 | 23.6 |
| c07_before_after | 89.2 | 6.2 | 24.3 | 7.0 | 22.0 | 22.6 |
| c08_scalar_share | 88.1 | 6.1 | 23.9 | 7.4 | 22.3 | 22.0 |
| c09_union_all | 89.5 | 6.8 | 24.0 | 7.4 | 21.9 | 23.3 |
| c10_day_region_grid | 89.2 | 7.1 | 24.5 | 7.4 | 22.1 | 22.8 |
| c11_star_month | 89.5 | 6.5 | 24.5 | 7.3 | 22.0 | 22.7 |
| c12_distinct | 89.4 | 6.3 | 24.1 | 6.8 | 21.7 | 22.8 |
| c13_id_range | 88.0 | 6.3 | 23.7 | 7.0 | 22.4 | 22.7 |
| c14_customer_history | 89.3 | 6.4 | 23.7 | 7.0 | 22.2 | 22.6 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 1.0 | - | 0.3 | - |
| IRDB | 0.5 | 11.7 | - | 0.4 | - |
| IRDB, no subquery cache | -0.4 | 0.2 | - | 0.4 | - |
| DuckDB | 0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.5 | 2.4 | - | 1.2 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


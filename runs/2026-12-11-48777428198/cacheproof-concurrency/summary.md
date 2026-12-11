# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 995.6 | 75.1 | 302.8 | 90.3 | 305.7 | 311.6 | **3.26×** | 55.8 · 1228.8 · 161.8 · 487.4 · 299.0 · 141.3 |
| 48 | 996.9 | 73.9 | 303.3 | 88.5 | 314.6 | 313.1 | **3.17×** | 91.1 · 2457.6 · 356.4 · 974.8 · 372.7 · 274.4 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 72.3 | 5.3 | 21.0 | 6.3 | 22.4 | 22.8 |
| c02_store_pivot | 71.1 | 5.3 | 21.3 | 6.4 | 22.2 | 22.1 |
| c03_margin_top | 71.1 | 5.1 | 21.6 | 6.3 | 22.6 | 22.8 |
| c04_having_band | 70.6 | 5.4 | 21.4 | 6.1 | 22.3 | 22.8 |
| c05_nested_in | 70.7 | 5.3 | 22.0 | 6.2 | 22.7 | 22.5 |
| c06_churn_not_in | 70.0 | 5.2 | 22.2 | 6.5 | 22.5 | 23.4 |
| c07_before_after | 71.9 | 5.3 | 21.7 | 6.6 | 22.7 | 22.0 |
| c08_scalar_share | 69.8 | 5.2 | 22.0 | 6.3 | 22.0 | 22.4 |
| c09_union_all | 70.8 | 5.3 | 21.7 | 6.4 | 22.8 | 22.4 |
| c10_day_region_grid | 71.4 | 5.4 | 20.9 | 6.6 | 23.3 | 21.9 |
| c11_star_month | 71.0 | 5.6 | 22.2 | 6.3 | 22.6 | 22.2 |
| c12_distinct | 71.3 | 5.0 | 21.3 | 6.3 | 22.8 | 22.4 |
| c13_id_range | 71.4 | 5.1 | 21.5 | 6.9 | 22.5 | 22.4 |
| c14_customer_history | 69.0 | 5.4 | 22.3 | 6.0 | 22.6 | 22.1 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.4 | 13.0 | - | 0.4 | - |
| IRDB, no subquery cache | 0.5 | 1.1 | - | 0.4 | - |
| DuckDB | -0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.3 | - | 1.1 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


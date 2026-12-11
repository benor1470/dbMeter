# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,276.6 | 119.5 | 343.7 | 113.0 | 295.7 | 310.6 | **3.71×** | 46.6 · 761.9 · 145.4 · 380.9 · 227.3 · 141.3 |
| 48 | 1,271.1 | 111.8 | 347.8 | 107.3 | 309.2 | 322.9 | **3.66×** | 72.7 · 1589.2 · 331.8 · 811.0 · 331.8 · 266.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.9 | 8.1 | 23.5 | 7.3 | 22.2 | 23.5 |
| c02_store_pivot | 89.2 | 7.5 | 25.0 | 7.7 | 22.5 | 22.6 |
| c03_margin_top | 91.4 | 8.0 | 24.7 | 7.7 | 22.0 | 23.4 |
| c04_having_band | 91.4 | 8.6 | 24.6 | 7.4 | 22.4 | 23.0 |
| c05_nested_in | 91.7 | 7.8 | 24.5 | 7.9 | 21.5 | 22.2 |
| c06_churn_not_in | 91.2 | 7.3 | 24.7 | 7.9 | 22.0 | 23.0 |
| c07_before_after | 91.4 | 7.8 | 24.0 | 7.3 | 22.3 | 22.8 |
| c08_scalar_share | 89.9 | 8.1 | 24.0 | 8.0 | 21.7 | 23.7 |
| c09_union_all | 90.9 | 8.4 | 24.8 | 7.6 | 21.8 | 22.9 |
| c10_day_region_grid | 91.4 | 7.2 | 24.6 | 7.8 | 21.5 | 23.2 |
| c11_star_month | 90.8 | 8.3 | 25.0 | 7.8 | 21.6 | 22.6 |
| c12_distinct | 90.1 | 7.7 | 24.3 | 7.7 | 22.1 | 23.3 |
| c13_id_range | 90.5 | 8.3 | 24.7 | 7.7 | 22.3 | 23.1 |
| c14_customer_history | 90.7 | 8.3 | 24.7 | 7.9 | 23.2 | 22.8 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 1.0 | - | 0.3 | - |
| IRDB | 0.5 | 12.6 | - | 0.4 | - |
| IRDB, no subquery cache | -0.1 | 0.3 | - | 0.4 | - |
| DuckDB | 0.1 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.6 | - | 1.2 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 2, 48 clients: 1 wrong


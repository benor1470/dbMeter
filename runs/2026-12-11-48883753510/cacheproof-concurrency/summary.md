# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1,278.7 | 112.3 | 350.5 | 109.2 | 312.6 | 319.8 | **3.65×** | 44.5 · 811.0 · 141.3 · 397.3 · 215.0 · 137.2 |
| 48 | 1,263.6 | 110.8 | 350.0 | 105.1 | 327.9 | 326.2 | **3.61×** | 74.8 · 1589.2 · 331.8 · 794.6 · 315.4 · 260.1 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 90.6 | 7.9 | 25.1 | 7.6 | 23.2 | 24.1 |
| c02_store_pivot | 90.8 | 8.1 | 25.8 | 7.5 | 24.4 | 23.2 |
| c03_margin_top | 91.2 | 7.8 | 24.9 | 7.5 | 23.7 | 23.1 |
| c04_having_band | 89.8 | 8.0 | 24.3 | 7.6 | 22.9 | 23.3 |
| c05_nested_in | 90.5 | 8.2 | 24.8 | 7.7 | 23.5 | 23.3 |
| c06_churn_not_in | 90.6 | 8.2 | 25.3 | 7.6 | 23.3 | 23.5 |
| c07_before_after | 89.1 | 8.2 | 25.3 | 7.6 | 23.3 | 23.5 |
| c08_scalar_share | 90.0 | 7.8 | 24.7 | 7.4 | 23.5 | 23.0 |
| c09_union_all | 90.3 | 8.0 | 25.0 | 7.7 | 23.3 | 22.5 |
| c10_day_region_grid | 90.7 | 7.7 | 24.5 | 7.7 | 23.2 | 23.3 |
| c11_star_month | 89.5 | 8.0 | 25.2 | 8.0 | 24.2 | 23.3 |
| c12_distinct | 92.0 | 7.6 | 25.0 | 7.6 | 22.4 | 24.8 |
| c13_id_range | 89.9 | 7.5 | 25.9 | 7.5 | 23.7 | 22.9 |
| c14_customer_history | 90.4 | 7.8 | 25.1 | 7.4 | 23.3 | 23.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.9 | - | 0.3 | - |
| IRDB | 0.3 | 13.0 | - | 0.4 | - |
| IRDB, no subquery cache | -0.2 | 0.1 | - | 0.3 | - |
| DuckDB | 0.0 | 0.5 | - | 0.7 | 0.0 |
| ClickHouse | 0.4 | 2.4 | - | 1.1 | - |
| RAMSQL | 0.5 | 0.9 | 0.7 | 0.5 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 48 clients: 1 wrong


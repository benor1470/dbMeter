# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,344.0 | 85.8 | 366.9 | 105.6 | 278.1 | 291.7 | **3.66×** | 17.2 · 331.8 · 44.5 · 145.4 · 123.9 · 57.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 96.6 | 6.5 | 25.8 | 7.3 | 21.0 | 20.0 |
| c02_store_pivot | 96.0 | 6.5 | 26.1 | 7.3 | 20.0 | 19.8 |
| c03_margin_top | 95.5 | 6.4 | 26.5 | 7.5 | 19.7 | 20.7 |
| c04_having_band | 96.3 | 5.6 | 25.9 | 7.5 | 19.8 | 20.1 |
| c05_nested_in | 95.6 | 6.4 | 26.1 | 7.6 | 19.6 | 21.1 |
| c06_churn_not_in | 94.8 | 6.3 | 25.9 | 7.4 | 19.9 | 20.5 |
| c07_before_after | 94.0 | 6.2 | 26.3 | 7.5 | 20.1 | 20.8 |
| c08_scalar_share | 94.8 | 5.6 | 26.3 | 7.3 | 20.0 | 20.4 |
| c09_union_all | 96.3 | 6.1 | 26.1 | 7.9 | 19.5 | 20.6 |
| c10_day_region_grid | 96.2 | 6.1 | 26.3 | 7.7 | 19.5 | 20.4 |
| c11_star_month | 97.1 | 6.0 | 25.4 | 7.4 | 20.2 | 20.6 |
| c12_distinct | 96.5 | 6.5 | 25.9 | 7.5 | 19.6 | 20.5 |
| c13_id_range | 95.0 | 6.2 | 26.1 | 7.9 | 19.4 | 20.6 |
| c14_customer_history | 96.8 | 6.2 | 27.1 | 7.7 | 19.7 | 20.5 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.4 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 4.7 | - | 0.3 | - |
| IRDB, no subquery cache | 0.1 | 0.4 | - | 0.3 | - |
| DuckDB | 0.1 | 0.3 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.7 | - | 1.1 | - |
| RAMSQL | 0.5 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 2, 8 clients: 1 wrong


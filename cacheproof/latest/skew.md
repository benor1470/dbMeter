# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**Valid evidence.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,399.4 | 90.5 | 364.9 | 108.8 | 276.4 | 284.1 | **3.84×** | 16.6 · 331.8 · 44.5 · 141.3 · 126.0 · 59.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 99.8 | 6.6 | 26.6 | 7.7 | 19.8 | 20.3 |
| c02_store_pivot | 99.8 | 6.5 | 26.5 | 7.6 | 19.5 | 20.3 |
| c03_margin_top | 100.7 | 6.7 | 25.9 | 7.8 | 19.6 | 20.3 |
| c04_having_band | 100.1 | 6.2 | 26.7 | 7.7 | 19.6 | 20.6 |
| c05_nested_in | 100.0 | 6.2 | 25.8 | 8.1 | 19.6 | 20.7 |
| c06_churn_not_in | 99.5 | 6.4 | 25.7 | 7.9 | 20.3 | 21.1 |
| c07_before_after | 100.2 | 6.5 | 26.0 | 7.7 | 19.5 | 20.2 |
| c08_scalar_share | 100.2 | 6.7 | 25.8 | 8.2 | 19.5 | 19.8 |
| c09_union_all | 100.6 | 6.5 | 25.7 | 7.9 | 20.5 | 19.5 |
| c10_day_region_grid | 99.7 | 6.5 | 26.6 | 7.5 | 19.9 | 20.8 |
| c11_star_month | 100.3 | 6.3 | 25.6 | 7.8 | 19.4 | 19.9 |
| c12_distinct | 98.5 | 6.3 | 25.3 | 7.8 | 19.3 | 19.3 |
| c13_id_range | 101.5 | 6.5 | 26.3 | 8.3 | 20.3 | 19.9 |
| c14_customer_history | 100.2 | 6.3 | 26.2 | 7.7 | 20.5 | 20.9 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.4 | 4.2 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.5 | - | 0.3 | - |
| DuckDB | 0.0 | 0.2 | - | 0.5 | 0.0 |
| ClickHouse | 0.3 | 1.8 | - | 1.2 | - |
| RAMSQL | 0.3 | 0.6 | 0.4 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reference engines' own errors and wrong answers (noted; they do not invalidate the evidence, and their timings still count):

- IRDB trial 3, 8 clients: 1 wrong


# Cache-proof comparison: Skewed data: 80% of sales on 1% of customers, half in 3 stores

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows (skewed); 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | DuckDB q/s | ClickHouse q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · DuckDB · CH · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 1,456.5 | 91.8 | 389.1 | 121.2 | 357.3 | 359.3 | **3.74×** | 16.6 · 331.8 · 41.5 · 137.2 · 215.0 · 52.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL | DuckDB | ClickHouse | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c01_cross_grid | 103.1 | 6.6 | 27.2 | 8.5 | 25.6 | 26.0 |
| c02_store_pivot | 104.0 | 6.7 | 27.6 | 8.7 | 25.5 | 26.4 |
| c03_margin_top | 105.1 | 6.4 | 27.8 | 8.2 | 25.4 | 25.7 |
| c04_having_band | 104.9 | 6.7 | 27.7 | 8.9 | 25.8 | 25.1 |
| c05_nested_in | 105.7 | 6.4 | 27.1 | 8.5 | 25.9 | 26.2 |
| c06_churn_not_in | 102.7 | 6.6 | 27.4 | 8.4 | 25.7 | 26.1 |
| c07_before_after | 102.3 | 6.6 | 28.0 | 9.0 | 25.2 | 24.3 |
| c08_scalar_share | 104.4 | 6.4 | 27.4 | 8.2 | 26.1 | 24.9 |
| c09_union_all | 104.6 | 6.3 | 28.1 | 8.4 | 26.8 | 25.2 |
| c10_day_region_grid | 103.5 | 6.5 | 26.9 | 8.7 | 25.4 | 25.8 |
| c11_star_month | 103.6 | 6.7 | 27.2 | 8.9 | 25.7 | 26.4 |
| c12_distinct | 103.3 | 6.3 | 27.8 | 8.8 | 25.8 | 26.1 |
| c13_id_range | 103.3 | 6.6 | 27.9 | 8.6 | 25.2 | 24.9 |
| c14_customer_history | 103.8 | 6.7 | 27.4 | 8.3 | 25.7 | 25.2 |

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.6 | - | 0.3 | - |
| IRDB | 0.5 | 5.6 | - | 0.3 | - |
| IRDB, no subquery cache | 0.4 | 0.5 | - | 0.3 | - |
| DuckDB | 0.1 | 0.2 | - | 0.5 | 0.0 |
| ClickHouse | 0.4 | 1.9 | - | 1.3 | - |
| RAMSQL | 0.6 | 0.9 | 0.6 | 0.3 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).
- DuckDB: embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it.
- ClickHouse: Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP.

Ratios are against the fastest of PostgreSQL, DuckDB, ClickHouse and IRDB, IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Issues:

- IRDB trial 3, 8 clients: 1 wrong


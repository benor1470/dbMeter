# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 944.9 | 78.0 | **12.11×** | 24.3 · 405.5 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 67.8 | 5.6 |
| c02_store_pivot | 66.0 | 5.9 |
| c03_margin_top | 68.8 | 5.9 |
| c04_having_band | 68.1 | 5.5 |
| c05_nested_in | 69.4 | 5.6 |
| c06_churn_not_in | 67.3 | 5.5 |
| c07_before_after | 68.2 | 5.4 |
| c08_scalar_share | 67.7 | 5.3 |
| c09_union_all | 68.1 | 5.5 |
| c10_day_region_grid | 67.8 | 5.5 |
| c11_star_month | 66.5 | 5.5 |
| c12_distinct | 64.8 | 5.6 |
| c13_id_range | 66.9 | 5.3 |
| c14_customer_history | 67.6 | 5.7 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 100.4 | 50.7 |
| 8 | PostgreSQL | 2,753.7 | 6.5 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.8 | - | 0.5 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


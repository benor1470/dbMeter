# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 750.4 | 59.0 | **12.73×** | 35.3 · 532.5 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 54.1 | 4.3 |
| c02_store_pivot | 53.3 | 3.9 |
| c03_margin_top | 53.3 | 4.2 |
| c04_having_band | 54.8 | 4.2 |
| c05_nested_in | 54.3 | 4.0 |
| c06_churn_not_in | 52.4 | 4.2 |
| c07_before_after | 52.2 | 4.3 |
| c08_scalar_share | 54.3 | 4.2 |
| c09_union_all | 53.9 | 4.1 |
| c10_day_region_grid | 53.1 | 4.3 |
| c11_star_month | 54.6 | 4.1 |
| c12_distinct | 52.4 | 4.9 |
| c13_id_range | 54.4 | 4.2 |
| c14_customer_history | 52.8 | 4.4 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 66.0 | 85.0 |
| 8 | PostgreSQL | 1,728.0 | 7.4 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.7 | - | 0.4 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


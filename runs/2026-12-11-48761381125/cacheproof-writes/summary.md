# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 1,035.8 | 77.5 | **13.36×** | 23.8 · 397.3 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 71.9 | 5.3 |
| c02_store_pivot | 73.8 | 5.7 |
| c03_margin_top | 74.5 | 5.7 |
| c04_having_band | 72.6 | 5.6 |
| c05_nested_in | 73.2 | 5.1 |
| c06_churn_not_in | 74.3 | 5.5 |
| c07_before_after | 73.6 | 5.7 |
| c08_scalar_share | 72.3 | 5.5 |
| c09_union_all | 75.4 | 5.7 |
| c10_day_region_grid | 76.9 | 5.6 |
| c11_star_month | 74.0 | 5.4 |
| c12_distinct | 74.7 | 5.4 |
| c13_id_range | 73.4 | 5.0 |
| c14_customer_history | 75.5 | 5.8 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 59.4 | 56.8 |
| 8 | PostgreSQL | 2,948.8 | 6.2 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.8 | - | 0.5 | - |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


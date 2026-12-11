# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 852.7 | 57.9 | **14.74×** | 32.5 · 548.9 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 61.0 | 4.1 |
| c02_store_pivot | 59.9 | 4.1 |
| c03_margin_top | 60.3 | 4.2 |
| c04_having_band | 58.3 | 4.2 |
| c05_nested_in | 59.9 | 3.9 |
| c06_churn_not_in | 60.0 | 4.4 |
| c07_before_after | 60.3 | 4.4 |
| c08_scalar_share | 61.1 | 4.3 |
| c09_union_all | 60.5 | 4.3 |
| c10_day_region_grid | 59.6 | 4.6 |
| c11_star_month | 61.5 | 4.5 |
| c12_distinct | 62.0 | 3.8 |
| c13_id_range | 61.8 | 4.0 |
| c14_customer_history | 59.8 | 4.3 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 43.9 | 91.1 |
| 8 | PostgreSQL | 1,289.1 | 11.1 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| PostgreSQL | 0.3 | 0.7 | - | 0.4 | - |
| RAMSQL | 0.5 | 1.0 | 0.7 | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.


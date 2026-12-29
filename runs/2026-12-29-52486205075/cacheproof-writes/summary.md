# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 1,101.0 | 73.1 | **15.06×** | 18.2 · 413.7 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 79.0 | 5.6 |
| c02_store_pivot | 77.8 | 5.3 |
| c03_margin_top | 78.2 | 5.4 |
| c04_having_band | 78.7 | 5.6 |
| c05_nested_in | 77.4 | 5.1 |
| c06_churn_not_in | 78.4 | 5.4 |
| c07_before_after | 77.5 | 5.4 |
| c08_scalar_share | 77.9 | 5.2 |
| c09_union_all | 78.0 | 5.0 |
| c10_day_region_grid | 78.1 | 5.0 |
| c11_star_month | 80.8 | 5.0 |
| c12_distinct | 78.9 | 5.1 |
| c13_id_range | 77.6 | 5.2 |
| c14_customer_history | 77.5 | 5.2 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 87.7 | 44.5 |
| 8 | PostgreSQL | 2,998.5 | 6.2 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.3 | 0.8 | 0.5 | 0.4 | - |
| PostgreSQL | 0.4 | 0.8 | - | 0.5 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49245286829 (key efaf1d7fb741)


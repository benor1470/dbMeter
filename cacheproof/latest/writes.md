# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL typed storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 800.5 | 64.1 | **12.50×** | 26.4 · 471.0 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 56.9 | 4.5 |
| c02_store_pivot | 56.8 | 4.5 |
| c03_margin_top | 58.8 | 4.7 |
| c04_having_band | 56.7 | 4.7 |
| c05_nested_in | 55.9 | 4.5 |
| c06_churn_not_in | 56.8 | 4.4 |
| c07_before_after | 56.9 | 4.5 |
| c08_scalar_share | 56.7 | 4.3 |
| c09_union_all | 58.1 | 4.6 |
| c10_day_region_grid | 57.1 | 4.7 |
| c11_star_month | 58.1 | 4.4 |
| c12_distinct | 57.7 | 4.8 |
| c13_id_range | 57.3 | 4.7 |
| c14_customer_history | 56.6 | 4.5 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 65.5 | 60.9 |
| 8 | PostgreSQL | 897.5 | 30.0 |

IRDB: not run. IRDB does not support changing data.

IRDB, no subquery cache: not run. IRDB does not support changing data.

DuckDB: not run. DuckDB is embedded: one process owns the database file, and the writers run in a second dbMeter process.

ClickHouse: not run. ClickHouse has no transactional row UPDATE (updates are asynchronous mutations).

### Memory (GB)

Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, in which DuckDB runs.

| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | Database file |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAMSQL | 0.6 | 1.0 | 0.7 | 0.4 | - |
| PostgreSQL | 0.3 | 0.7 | - | 0.4 | - |

Engine setups:

- PostgreSQL: tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers sized to it), indexes on sales(date_key) and sales(customer_id, date_key).

Ratios are against PostgreSQL. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919 (key ee3e3dab2e23)


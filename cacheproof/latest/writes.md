# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 699.8 | 52.6 | **13.31×** | 43.5 · 614.4 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 49.9 | 3.7 |
| c02_store_pivot | 49.7 | 3.7 |
| c03_margin_top | 49.6 | 4.1 |
| c04_having_band | 49.9 | 4.0 |
| c05_nested_in | 50.3 | 3.9 |
| c06_churn_not_in | 50.5 | 3.9 |
| c07_before_after | 49.0 | 4.1 |
| c08_scalar_share | 51.0 | 3.5 |
| c09_union_all | 49.3 | 3.5 |
| c10_day_region_grid | 49.4 | 3.8 |
| c11_star_month | 50.1 | 3.9 |
| c12_distinct | 50.8 | 3.7 |
| c13_id_range | 50.7 | 3.7 |
| c14_customer_history | 49.8 | 3.9 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 32.1 | 119.8 |
| 8 | PostgreSQL | 1,123.9 | 9.1 |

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

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key a9b03def31a0)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520 (key 8b0a93f14174)


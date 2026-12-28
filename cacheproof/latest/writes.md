# Cache-proof comparison: 8 readers while 2 clients keep updating sales and customers

**Valid evidence.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL dense storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 896.5 | 95.8 | **9.36×** | 30.0 · 323.6 |

### Per template, 8 clients (median q/s)

| Template | RAMSQL | PostgreSQL |
| --- | ---: | ---: |
| c01_cross_grid | 63.6 | 6.9 |
| c02_store_pivot | 66.6 | 6.8 |
| c03_margin_top | 64.4 | 6.9 |
| c04_having_band | 64.7 | 7.1 |
| c05_nested_in | 63.9 | 6.8 |
| c06_churn_not_in | 64.6 | 7.0 |
| c07_before_after | 63.4 | 7.0 |
| c08_scalar_share | 64.9 | 7.1 |
| c09_union_all | 63.8 | 6.8 |
| c10_day_region_grid | 62.8 | 6.9 |
| c11_star_month | 61.8 | 6.7 |
| c12_distinct | 65.4 | 6.5 |
| c13_id_range | 62.9 | 6.7 |
| c14_customer_history | 63.7 | 6.7 |

### Writes during the reads (2 writer clients)

| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |
| ---: | --- | ---: | ---: |
| 8 | RAMSQL | 53.3 | 78.8 |
| 8 | PostgreSQL | 2,964.1 | 6.1 |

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

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/50600834266 (key 3ba25b0f23bc)
- RAMSQL: https://github.com/benor1470/dbMeter/actions/runs/50256256504 (key 750d3f46e1d1)


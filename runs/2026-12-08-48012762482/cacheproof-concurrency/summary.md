# Cache-proof comparison: 24 and 48 clients on the same 4 vCPUs

**INVALID OR INCOMPLETE — see the issues below.**

1,000,000 sales rows; 14 query templates picked at random per execution; 3 trial(s) of 60 s measured per client count; RAMSQL compact storage; 20,000 distinct parameter rows per template and run, never reused against the same server process. Every execution was checked against an independently computed fingerprint.

| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | IRDB, no subquery cache q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB · IRDB no cache) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | not scored | 25.3 | 271.7 | 250.4 | - | - · 2719.7 · 256.0 · 186.4 |
| 48 | not scored | 26.5 | 295.2 | 255.9 | - | - · 4784.1 · 389.1 · 348.2 |

### Per template, 48 clients (median q/s)

| Template | RAMSQL | PostgreSQL | IRDB | IRDB, no subquery cache |
| --- | ---: | ---: | ---: | ---: |
| c01_cross_grid | - | 1.9 | 21.3 | 18.1 |
| c02_store_pivot | - | 1.9 | 21.0 | 17.9 |
| c03_margin_top | - | 1.9 | 21.3 | 18.5 |
| c04_having_band | - | 1.9 | 21.4 | 18.0 |
| c05_nested_in | - | 1.9 | 20.4 | 18.2 |
| c06_churn_not_in | - | 1.9 | 21.2 | 17.3 |
| c07_before_after | - | 1.9 | 20.8 | 18.7 |
| c08_scalar_share | - | 1.9 | 20.5 | 18.1 |
| c09_union_all | - | 2.0 | 20.9 | 18.0 |
| c10_day_region_grid | - | 1.8 | 21.9 | 18.0 |
| c11_star_month | - | 1.9 | 21.5 | 18.8 |
| c12_distinct | - | 1.8 | 22.3 | 17.8 |
| c13_id_range | - | 1.9 | 21.4 | 18.9 |
| c14_customer_history | - | 1.8 | 20.3 | 18.1 |

Ratios are against the faster of PostgreSQL and IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown for comparison only. Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.

Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the harness, the data and the runner). Results from different runs come from different VMs of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key 3b3be368464f)
- IRDB, no subquery cache: https://github.com/benor1470/dbMeter/actions/runs/47984221664 (key aa8f1f629182)

Issues:

- RAMSQL: RuntimeError: server on port 5433 exited before accepting connections (exit code 1); server output:
error: BudgetExceeded
- RAMSQL: cache-proof correctness checks failed (see ramsql/checks.txt)
- RAMSQL: not every trial and client count produced a report


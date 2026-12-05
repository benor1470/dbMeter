# RAMSQL 0.3.0-beta.3 vs PostgreSQL 18.3 / IRDB

BI suite, nocache mix, 2M sales rows. Newest run per engine and user count. Generated from results/all_runs.csv.

Sessions used: RAMSQL 0.3.0-beta.3 2026-11-30 (`bi/ramsql/runs (nocache)`); PostgreSQL 18.3 2026-11-30 (`bi/pg/runs (nocache)`); IRDB 2026-11-30 (`bi/irdb/runs (nocache)`)

## Throughput (queries/s, all users together)

| users | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL | RAMSQL vs IRDB |
|---|---:|---:|---:|---:|---:|
| 1 | 2.3 | 1.7 | 74.6 | 1.4x | 1/31.8x |
| 32 | 7.6 | 5.6 | 200.4 | 1.4x | 1/26.3x |

## Latency per query execution (ms): p50 / p95

| users | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB |
|---|---:|---:|---:|
| 1 | 372.7 / 958.5 | 364.5 / 1,884.2 | 5.3 / 80.9 |
| 32 | 3,440.6 / 7,143.4 | 3,899.4 / 11,141.1 | 141.3 / 340.0 |

## Correctness

Every execution in the mix is checked against the expected answer.

| engine | executions | verified | wrong | errors | checks |
|---|---:|---:|---:|---:|---:|
| RAMSQL 0.3.0-beta.3 | 483 | 453 | 0 | 0 | 24/24 passed |
| PostgreSQL 18.3 | 364 | 339 | 0 | 0 | 24/24 passed |
| IRDB | 12,394 | 11,510 | 0 | 2,747 | 22/24 passed (failed: x07_correlated_exists, x08_cross_then_left_join) |

Errors:

- IRDB, 1 users, q05_above_avg_customers: 221 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`
- IRDB, 1 users, q09_store_month_stats: 249 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`
- IRDB, 1 users, q10_best_store: 287 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`
- IRDB, 32 users, q05_above_avg_customers: 670 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`
- IRDB, 32 users, q09_store_month_stats: 661 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`
- IRDB, 32 users, q10_best_store: 659 errors, e.g. `IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an instance of an object. [SQLState 42000]`

## Per query at 32 users: p50 ms (queries/s)

| query | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL (p50) | RAMSQL vs IRDB (p50) |
|---|---:|---:|---:|---:|---:|
| q01_region_quarter | 3,637.2 (0.69) | 4,096.0 (0.21) | 113.7 (15.30) | 1.1x | 1/32.0x |
| q02_category_pivot | 3,178.5 (0.36) | 9,830.4 (0.43) | 87.0 (15.21) | 3.1x | 1/36.5x |
| q03_top_products | 3,440.6 (0.34) | 11,141.1 (0.35) | 307.2 (14.90) | 3.2x | 1/11.2x |
| q04_segment_country_discount | 4,259.8 (0.59) | 3,113.0 (0.27) | 126.0 (15.66) | 1/1.4x | 1/33.8x |
| q05_above_avg_customers | 3,375.1 (0.71) | 5,439.5 (0.41) |  | 1.6x |  |
| q06_nested_in | 4,030.5 (0.45) | 2,981.9 (0.35) | 137.2 (15.37) | 1/1.4x | 1/29.4x |
| q07_churn_exists | 4,161.5 (0.34) | 3,571.7 (0.35) | 149.5 (15.39) | 1/1.2x | 1/27.8x |
| q08_cross_join_grid | 2,850.8 (0.42) | 1,024.0 (0.43) | 145.4 (15.55) | 1/2.8x | 1/19.6x |
| q09_store_month_stats | 3,047.4 (0.51) | 2,981.9 (0.37) |  | 1/1.0x |  |
| q10_best_store | 2,785.3 (0.41) | 2,916.4 (0.27) |  | 1.0x |  |
| q11_rank_in_category | 3,113.0 (0.55) | 3,571.7 (0.33) | 126.0 (16.15) | 1.1x | 1/24.7x |
| q12_yoy_category | 2,588.7 (0.32) | 5,439.5 (0.29) | 145.4 (15.15) | 2.1x | 1/17.8x |
| q13_monthly_active | 3,375.1 (0.61) | 7,929.9 (0.41) | 145.4 (16.08) | 2.3x | 1/23.2x |
| q14_brand_weekend | 3,113.0 (0.49) | 3,440.6 (0.29) | 126.0 (15.88) | 1.1x | 1/24.7x |
| q15_union_rollup | 3,833.9 (0.45) | 8,323.1 (0.49) | 290.8 (15.32) | 2.2x | 1/13.2x |
| q16_store_drilldown | 2,588.7 (0.41) | 1,024.0 (0.33) | 82.9 (14.46) | 1/2.5x | 1/31.2x |

Ratios: above 1x means RAMSQL is faster.

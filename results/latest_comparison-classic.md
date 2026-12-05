# RAMSQL 0.3.0-beta.3 vs PostgreSQL 18.3 / IRDB

BI suite, classic mix, 2M sales rows. Newest test session per engine. Generated from results/all_runs.csv.

Sessions used: RAMSQL 0.3.0-beta.3 2026-11-30 (`bi/ramsql/runs (main)`); PostgreSQL 18.3 2026-11-30 (`bi/pg/runs (main)`); IRDB 2026-11-30 (`bi/irdb/runs (main)`)

## Throughput (queries/s, all users together)

| users | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL | RAMSQL vs IRDB |
|---|---:|---:|---:|---:|---:|
| 1 | 3.0 | 2.0 | 79.1 | 1.5x faster | 26.7x slower |
| 8 | 3.0 | 5.6 | 211.5 | 1.8x slower | 69.6x slower |
| 32 | 13.0 | 5.6 | 217.3 | 2.3x faster | 16.7x slower |
| 48 | 2.1 | 5.7 | 230.0 | 2.7x slower | 107.8x slower |

## Latency per query execution (ms): p50 / p95

| users | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB |
|---|---:|---:|---:|
| 1 | 243.7 / 843.8 | 282.6 / 1,851.4 | 5.1 / 78.8 |
| 8 | 1,294.3 / 9,568.3 | 843.8 / 3,571.7 | 25.9 / 137.2 |
| 32 | 2,129.9 / 4,522.0 | 3,833.9 / 11,927.6 | 128.0 / 315.4 |
| 48 | 5,046.3 / 40,370.2 | 6,094.8 / 16,121.9 | 182.3 / 421.9 |

## Correctness

Every execution in the mix is checked against the expected answer.

| engine | executions | verified | wrong | errors | checks |
|---|---:|---:|---:|---:|---:|
| RAMSQL 0.3.0-beta.3 | 1,365 | 1,280 | 0 | 5 | 24/24 passed |
| PostgreSQL 18.3 | 1,225 | 1,143 | 0 | 0 | 24/24 passed |
| IRDB | 44,330 | 41,633 | 0 | 0 | 22/24 passed (failed: x07_correlated_exists, x08_cross_then_left_join) |

Errors:

- RAMSQL 0.3.0-beta.3, 48 users, q01_region_quarter: 1 errors, e.g. `An I/O error occurred while sending to the backend. [SQLState 08006] <- SocketException: Connection reset`
- RAMSQL 0.3.0-beta.3, 48 users, q04_segment_country_discount: 1 errors, e.g. `An I/O error occurred while sending to the backend. [SQLState 08006] <- SocketException: Connection reset`
- RAMSQL 0.3.0-beta.3, 48 users, q05_above_avg_customers: 1 errors, e.g. `An I/O error occurred while sending to the backend. [SQLState 08006] <- SocketException: Connection reset`
- RAMSQL 0.3.0-beta.3, 48 users, q10_best_store: 1 errors, e.g. `An I/O error occurred while sending to the backend. [SQLState 08006] <- SocketException: Connection reset`
- RAMSQL 0.3.0-beta.3, 48 users, q15_union_rollup: 1 errors, e.g. `An I/O error occurred while sending to the backend. [SQLState 08006] <- SocketException: Connection reset`

## Per query at 32 users: p50 ms (queries/s)

| query | RAMSQL 0.3.0-beta.3 | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL (p50) | RAMSQL vs IRDB (p50) |
|---|---:|---:|---:|---:|---:|
| q01_region_quarter | 2,523.1 (0.80) | 3,375.1 (0.23) | 99.3 (13.20) | 1.3x faster | 25.4x slower |
| q02_category_pivot | 2,588.7 (0.85) | 10,616.8 (0.44) | 78.8 (13.25) | 4.1x faster | 32.8x slower |
| q03_top_products | 2,457.6 (0.86) | 11,927.6 (0.44) | 282.6 (14.37) | 4.9x faster | 8.7x slower |
| q04_segment_country_discount | 2,916.4 (0.64) | 3,637.2 (0.39) | 113.7 (14.70) | 1.2x faster | 25.7x slower |
| q05_above_avg_customers | 1,884.2 (0.93) | 5,570.6 (0.35) | 274.4 (13.82) | 3.0x faster | 6.9x slower |
| q06_nested_in | 2,392.1 (0.81) | 2,588.7 (0.36) | 113.7 (13.37) | 1.1x faster | 21.0x slower |
| q07_churn_exists | 2,129.9 (0.70) | 3,440.6 (0.23) | 130.0 (13.73) | 1.6x faster | 16.4x slower |
| q08_cross_join_grid | 1,785.9 (0.97) | 1,040.4 (0.32) | 130.0 (12.24) | 1.7x slower | 13.7x slower |
| q09_store_month_stats | 2,048.0 (0.70) | 2,916.4 (0.32) | 117.8 (14.30) | 1.4x faster | 17.4x slower |
| q10_best_store | 1,851.4 (0.89) | 2,588.7 (0.39) | 137.2 (13.13) | 1.4x faster | 13.5x slower |
| q11_rank_in_category | 1,818.6 (0.69) | 3,309.6 (0.36) | 111.6 (12.84) | 1.8x faster | 16.3x slower |
| q12_yoy_category | 2,048.0 (0.93) | 5,308.4 (0.32) | 115.7 (13.29) | 2.6x faster | 17.7x slower |
| q13_monthly_active | 1,818.6 (0.91) | 7,929.9 (0.33) | 128.0 (13.88) | 4.4x faster | 14.2x slower |
| q14_brand_weekend | 2,129.9 (0.74) | 3,244.0 (0.35) | 111.6 (14.13) | 1.5x faster | 19.1x slower |
| q15_union_rollup | 2,523.1 (0.63) | 8,519.7 (0.39) | 239.6 (13.47) | 3.4x faster | 10.5x slower |
| q16_store_drilldown | 1,556.5 (0.94) | 942.1 (0.36) | 72.7 (13.54) | 1.7x slower | 21.4x slower |

Faster/slower = RAMSQL 0.3.0-beta.3 compared with that engine.

## Read/write isolation (transfers must never change the audited total)

| engine | clients | transfers/s | transfer errors | error % | audits/s | audits verified | wrong totals | first error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAMSQL 0.3.0-beta.3 | 32 | 629 | 29,760 | 60.8% | 1,616 | 49,386 | 0 | ERROR: out of row versions for this table (capacity "versions_per_table") [SQLState 53200] |
| PostgreSQL 18.3 | 32 | 30,552 | 0 | 0.0% | 30,570 | 917,193 | 0 |  |
| IRDB | 32 | 0 | 166,082 | 100.0% | 5,536 | 166,103 | 0 | IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an insta |

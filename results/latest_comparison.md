# RAMSQL 0.4.3 (51ac1ea) vs PostgreSQL 18.3 / IRDB

BI suite, cacheproof mix, 2M sales rows. Newest test session per engine. Generated from results/all_runs.csv.

Sessions used: RAMSQL 0.4.3 (51ac1ea) 2026-12-04 (`bi/ramsql/20261204-230238-cacheproof`); PostgreSQL 18.3 2026-12-04 (`bi/pg/20261204-224546-cacheproof`); IRDB 2026-12-04 (`bi/irdb/20261204-225216-cacheproof`)

Note: IRDB ran q05 without cache busting (it fails them with any bound parameter); its subquery cache is off (nocache=true).

## Throughput (queries/s, all users together)

| users | RAMSQL 0.4.3 (51ac1ea) | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL | RAMSQL vs IRDB |
|---|---:|---:|---:|---:|---:|
| 1 | 2.4 | 2.0 | 84.9 | 1.2x faster | 36.1x slower |
| 8 | 3.0 | 6.2 | 232.5 | 2.0x slower | 76.9x slower |
| 32 | 9.2 | 6.0 | 244.5 | 1.5x faster | 26.7x slower |
| 48 | 1.9 | 6.2 | 250.0 | 3.2x slower | 129.8x slower |

## Latency per query execution (ms): p50 / p95

| users | RAMSQL 0.4.3 (51ac1ea) | PostgreSQL 18.3 | IRDB |
|---|---:|---:|---:|
| 1 | 364.5 / 942.1 | 315.4 / 1,523.7 | 4.4 / 78.8 |
| 8 | 1,949.7 / 4,096.0 | 778.2 / 3,571.7 | 24.3 / 123.9 |
| 32 | 3,047.4 / 6,094.8 | 3,637.2 / 11,403.3 | 113.7 / 282.6 |
| 48 | 4,161.5 / 7,929.9 | 5,439.5 / 15,597.6 | 170.0 / 397.3 |

## Correctness

Every execution in the mix is checked against the expected answer.

| engine | executions | verified | wrong | errors | checks |
|---|---:|---:|---:|---:|---:|
| RAMSQL 0.4.3 (51ac1ea) | 1,045 | 1,045 | 0 | 0 | 24/24 passed |
| PostgreSQL 18.3 | 1,313 | 1,313 | 0 | 0 | 24/24 passed |
| IRDB | 48,787 | 48,787 | 0 | 0 | 22/24 passed (failed: x07_correlated_exists, x08_cross_then_left_join) |

## Per query at 32 users: p50 ms (queries/s)

| query | RAMSQL 0.4.3 (51ac1ea) | PostgreSQL 18.3 | IRDB | RAMSQL vs PostgreSQL (p50) | RAMSQL vs IRDB (p50) |
|---|---:|---:|---:|---:|---:|
| p01_region_quarter_month | 2,523.1 (0.62) | 1,359.9 (0.26) | 66.6 (13.37) | 1.9x slower | 37.9x slower |
| p11_rank_month | 2,981.9 (0.51) | 1,458.2 (0.32) | 89.1 (12.71) | 2.0x slower | 33.5x slower |
| p12_before_after | 2,785.3 (0.46) | 4,096.0 (0.33) | 109.6 (12.79) | 1.5x faster | 25.4x slower |
| q01_region_quarter | 3,440.6 (0.46) | 3,768.3 (0.36) | 93.2 (13.04) | 1.1x faster | 36.9x slower |
| q02_category_pivot | 2,785.3 (0.37) | 9,830.4 (0.34) | 72.7 (12.54) | 3.5x faster | 38.3x slower |
| q03_top_products | 3,571.7 (0.46) | 11,665.4 (0.33) | 256.0 (12.49) | 3.3x faster | 14.0x slower |
| q04_segment_country_discount | 3,113.0 (0.42) | 3,309.6 (0.45) | 105.5 (12.41) | 1.1x faster | 29.5x slower |
| q05_above_avg_customers | 3,637.2 (0.40) | 10,092.5 (0.27) | 256.0 (13.72) | 2.8x faster | 14.2x slower |
| q06_nested_in | 3,702.8 (0.56) | 2,392.1 (0.23) | 109.6 (12.51) | 1.5x slower | 33.8x slower |
| q07_churn_exists | 3,506.2 (0.43) | 3,244.0 (0.36) | 126.0 (13.34) | 1.1x slower | 27.8x slower |
| q08_cross_join_grid | 2,654.2 (0.51) | 1,040.4 (0.30) | 113.7 (12.61) | 2.6x slower | 23.4x slower |
| q09_store_month_stats | 2,326.5 (0.37) | 2,850.8 (0.28) | 109.6 (12.71) | 1.2x faster | 21.2x slower |
| q10_best_store | 3,047.4 (0.60) | 4,784.1 (0.30) | 123.9 (13.14) | 1.6x faster | 24.6x slower |
| q11_rank_in_category | 2,392.1 (0.51) | 3,309.6 (0.36) | 103.4 (13.54) | 1.4x faster | 23.1x slower |
| q12_yoy_category | 1,949.7 (0.46) | 4,784.1 (0.32) | 115.7 (12.34) | 2.5x faster | 16.8x slower |
| q13_monthly_active | 2,719.7 (0.54) | 8,519.7 (0.30) | 115.7 (12.94) | 3.1x faster | 23.5x slower |
| q14_brand_weekend | 3,244.0 (0.46) | 3,047.4 (0.41) | 105.5 (12.19) | 1.1x slower | 30.8x slower |
| q15_union_rollup | 3,702.8 (0.49) | 9,044.0 (0.24) | 231.4 (13.24) | 2.4x faster | 16.0x slower |
| q16_store_drilldown | 2,457.6 (0.49) | 974.8 (0.26) | 63.0 (12.87) | 2.5x slower | 39.0x slower |

Faster/slower = RAMSQL 0.4.3 (51ac1ea) compared with that engine.

## Read/write isolation (transfers must never change the audited total)

| engine | clients | transfers/s | transfer errors | error % | audits/s | audits verified | wrong totals | first error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAMSQL 0.4.3 (51ac1ea) | 32 | 518 | 36,888 | 70.1% | 1,744 | 52,908 | 0 | ERROR: out of row versions for this table (capacity "versions_per_table") [SQLState 53200] |
| PostgreSQL 18.3 | 32 | 33,216 | 0 | 0.0% | 33,242 | 997,340 | 0 |  |
| IRDB | 32 | 0 | 163,766 | 100.0% | 5,474 | 164,301 | 0 | IRDB prepare failed: Server Side Exception trying to run Query. Object reference not set to an insta |

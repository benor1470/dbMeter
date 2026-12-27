# Proven significant RAMSQL advantage

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 1,797.10 | 37.22 | 584.43 | **3.07×** |
| s1000000_filter/8 | 2,917.71 | 47.03 | 816.88 | **3.57×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 112,816.70 | 13,739.98 | 1,660.82 | **8.21×** |
| s100000_pk/8 | 476,909.38 | 62,010.78 | 3,253.54 | **7.69×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 12,675.12 | 433.41 | 1,999.82 | **6.34×** |
| s100000_filter/8 | 26,729.69 | 921.27 | 4,002.77 | **6.68×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 107,634.27 | 12,660.85 | 697.90 | **8.50×** |
| s1000000_pk/8 | 463,644.35 | 58,246.02 | 998.62 | **7.96×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,929.07 | 29.05 | 14.81 | **66.40×** |
| s1000000_topn/8 | 4,579.72 | 35.44 | 38.77 | **118.12×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 7,362.47 | 94.87 | 133.78 | **55.04×** |
| s100000_topn/8 | 18,703.12 | 215.26 | 361.32 | **51.76×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,784.72 | 5.95 | 362.54 | **7.68×** |
| mixed/8 | 7,004.05 | 9.76 | 532.13 | **13.16×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 468.39 · 0.20 | 0.97 · 114.96 | 60.33 · 10.11 |
| s2_category | 230.98 · 0.24 | 0.46 · 1261.57 | 30.57 · 14.72 |
| s3_top_products | 461.13 · 0.95 | 0.98 · 58.78 | 60.33 · 5.44 |
| s4_segment_discount | 462.58 · 0.43 | 1.18 · 117.76 | 60.78 · 9.34 |
| s5_high_value_customers | 231.51 · 1.29 | 0.53 · 141.31 | 30.53 · 7.74 |
| s6_store_category_mix | 930.13 · 0.90 | 1.92 · 32.51 | 120.66 · 8.32 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1161.38 · 2.53 | 1.60 · 1064.96 | 88.35 · 40.45 |
| s2_category | 586.42 · 2.53 | 0.89 · 7012.35 | 44.53 · 50.69 |
| s3_top_products | 1165.81 · 2.85 | 1.61 · 462.85 | 88.64 · 20.22 |
| s4_segment_discount | 1170.40 · 2.78 | 1.56 · 1280.92 | 87.39 · 39.42 |
| s5_high_value_customers | 583.39 · 3.29 | 0.90 · 808.60 | 43.53 · 32.00 |
| s6_store_category_mix | 2335.19 · 3.42 | 3.10 · 223.23 | 177.12 · 33.28 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52119545871/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 425.40 | 0.65 | 47.13 | **9.03×** |
| mixed/8 | 524.95 | 0.96 | 65.08 | **8.07×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 71.16 · 10.88 | 0.05 · 1458.17 | 7.78 · 25.86 |
| q2_category_rank | 34.72 · 0.43 | 0.05 · 8418.67 | 4.05 · 87.04 |
| q3_top_products | 70.36 · 2.33 | 0.07 · 315.39 | 7.95 · 18.69 |
| q4_segment_discount_rollup | 71.43 · 0.69 | 0.15 · 1654.62 | 7.93 · 50.69 |
| q5_high_value_customers | 35.12 · 1.74 | 0.05 · 494.77 | 3.76 · 8.00 |
| q6_store_category_mix | 139.03 · 3.23 | 0.28 · 153.60 | 15.68 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 87.18 · 91.14 | 0.17 · 7012.35 | 10.55 · 174.08 |
| q2_category_rank | 42.98 · 61.95 | 0.07 · 41418.75 | 5.65 · 260.10 |
| q3_top_products | 88.14 · 61.95 | 0.18 · 1949.62 | 10.91 · 157.69 |
| q4_segment_discount_rollup | 87.12 · 61.95 | 0.11 · 11927.55 | 10.44 · 413.69 |
| q5_high_value_customers | 43.93 · 62.98 | 0.08 · 2523.14 | 5.56 · 137.22 |
| q6_store_category_mix | 174.62 · 66.56 | 0.29 · 679.20 | 22.01 · 121.86 |



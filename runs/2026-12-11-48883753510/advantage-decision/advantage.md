# Proven significant RAMSQL advantage

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,440.68 | 66.87 | 524.16 | **4.66×** |
| s1000000_filter/8 | 4,043.67 | 84.78 | 698.08 | **5.79×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 237,612.72 | 35,099.88 | 2,530.43 | **6.77×** |
| s100000_pk/8 | 931,453.53 | 192,784.43 | 4,347.22 | **4.83×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 13,974.12 | 420.64 | 2,302.92 | **6.07×** |
| s100000_filter/8 | 26,353.88 | 939.49 | 4,308.01 | **6.12×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 141,439.45 | 27,884.87 | 1,120.23 | **5.07×** |
| s1000000_pk/8 | 662,021.57 | 133,060.55 | 1,730.08 | **4.98×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 2,103.40 | 29.68 | 15.53 | **70.87×** |
| s1000000_topn/8 | 4,678.68 | 36.48 | 44.48 | **105.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 15,131.32 | 153.64 | 163.53 | **92.53×** |
| s100000_topn/8 | 35,431.12 | 368.40 | 425.88 | **83.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,465.48 | 5.29 | 327.50 | **7.53×** |
| mixed/8 | 6,517.31 | 9.02 | 481.99 | **13.52×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 408.03 · 0.16 | 0.85 · 123.90 | 54.61 · 10.62 |
| s2_category | 202.60 · 0.23 | 0.43 · 1359.87 | 27.30 · 17.66 |
| s3_top_products | 409.06 · 1.14 | 0.93 · 64.82 | 55.38 · 5.44 |
| s4_segment_discount | 409.04 · 0.47 | 0.90 · 131.82 | 55.66 · 10.62 |
| s5_high_value_customers | 202.43 · 1.49 | 0.48 · 145.41 | 27.18 · 8.83 |
| s6_store_category_mix | 825.95 · 1.04 | 1.73 · 36.35 | 107.53 · 9.09 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1082.53 · 2.72 | 1.54 · 1254.28 | 81.02 · 42.49 |
| s2_category | 542.16 · 2.72 | 0.74 · 7929.85 | 40.78 · 53.76 |
| s3_top_products | 1089.65 · 3.04 | 1.44 · 614.40 | 80.72 · 21.25 |
| s4_segment_discount | 1078.00 · 2.98 | 1.58 · 1390.22 | 79.53 · 41.47 |
| s5_high_value_customers | 542.73 · 3.55 | 0.65 · 860.16 | 39.68 · 33.28 |
| s6_store_category_mix | 2176.97 · 3.68 | 2.98 · 251.90 | 161.53 · 36.35 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 360.95 | 0.59 | 41.56 | **8.69×** |
| mixed/8 | 442.94 | 0.90 | 55.05 | **8.05×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 60.85 · 12.93 | 0.11 · 1718.87 | 6.81 · 33.28 |
| q2_category_rank | 29.80 · 0.76 | 0.05 · 8654.35 | 3.75 · 84.99 |
| q3_top_products | 61.46 · 2.53 | 0.08 · 397.31 | 6.58 · 22.78 |
| q4_segment_discount_rollup | 60.46 · 0.92 | 0.11 · 2195.45 | 7.03 · 61.95 |
| q5_high_value_customers | 29.65 · 2.14 | 0.05 · 628.72 | 3.63 · 7.74 |
| q6_store_category_mix | 119.68 · 3.55 | 0.20 · 181.65 | 13.91 · 11.39 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 73.49 · 107.52 | 0.15 · 7667.71 | 9.09 · 210.94 |
| q2_category_rank | 37.92 · 70.66 | 0.07 · 54001.66 | 4.86 · 290.81 |
| q3_top_products | 73.58 · 70.66 | 0.17 · 1785.86 | 9.06 · 182.27 |
| q4_segment_discount_rollup | 73.24 · 70.66 | 0.15 · 15053.50 | 9.62 · 479.23 |
| q5_high_value_customers | 36.78 · 70.66 | 0.09 · 3112.96 | 4.75 · 153.60 |
| q6_store_category_mix | 148.52 · 76.80 | 0.28 · 1091.60 | 17.62 · 133.12 |



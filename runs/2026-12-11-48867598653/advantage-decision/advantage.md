# Proven significant RAMSQL advantage

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,568.82 | 188.55 | 181.74 | **71.96×** |
| s100000_topn/8 | 34,934.63 | 413.31 | 484.20 | **72.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 13,000.97 | 475.19 | 2,630.06 | **4.94×** |
| s100000_filter/8 | 31,918.63 | 1,009.98 | 5,342.42 | **5.97×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 152,166.81 | 30,875.40 | 1,171.27 | **4.93×** |
| s1000000_pk/8 | 709,207.63 | 140,382.81 | 1,805.78 | **5.05×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 242,052.03 | 34,305.05 | 2,471.27 | **7.06×** |
| s100000_pk/8 | 927,611.52 | 191,211.55 | 4,317.21 | **4.85×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,353.97 | 46.28 | 722.25 | **3.26×** |
| s1000000_filter/8 | 3,802.28 | 61.24 | 1,029.44 | **3.69×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,149.78 | 17.81 | 13.50 | **64.57×** |
| s1000000_topn/8 | 2,537.27 | 20.25 | 36.13 | **70.23×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,627.87 | 5.39 | 353.82 | **7.43×** |
| mixed/8 | 6,910.52 | 9.43 | 506.72 | **13.64×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 437.59 · 0.40 | 0.90 · 109.57 | 57.96 · 10.11 |
| s2_category | 218.45 · 0.31 | 0.50 · 1278.22 | 30.05 · 15.23 |
| s3_top_products | 439.64 · 1.23 | 0.77 · 59.58 | 60.42 · 5.44 |
| s4_segment_discount | 440.04 · 0.69 | 0.90 · 119.81 | 59.61 · 9.86 |
| s5_high_value_customers | 214.78 · 1.61 | 0.47 · 141.31 | 29.23 · 8.57 |
| s6_store_category_mix | 877.77 · 1.04 | 1.85 · 33.28 | 115.83 · 8.57 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1152.11 · 2.65 | 1.78 · 974.85 | 85.18 · 41.47 |
| s2_category | 577.85 · 2.72 | 0.82 · 7143.42 | 42.53 · 52.73 |
| s3_top_products | 1150.71 · 2.98 | 1.69 · 564.94 | 85.88 · 19.71 |
| s4_segment_discount | 1147.98 · 2.91 | 1.68 · 1163.26 | 85.03 · 39.42 |
| s5_high_value_customers | 576.92 · 3.42 | 0.75 · 934.13 | 42.39 · 32.51 |
| s6_store_category_mix | 2304.95 · 3.62 | 2.92 · 227.33 | 168.01 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48867598653/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 535.05 | 0.76 | 60.12 | **8.90×** |
| mixed/8 | 676.03 | 1.51 | 83.84 | **8.06×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 88.83 · 8.83 | 0.12 · 993.57 | 9.88 · 20.22 |
| q2_category_rank | 44.88 · 0.63 | 0.08 · 6488.06 | 5.15 · 78.85 |
| q3_top_products | 89.08 · 1.94 | 0.08 · 237.85 | 10.79 · 16.64 |
| q4_segment_discount_rollup | 88.45 · 0.82 | 0.17 · 1294.34 | 10.23 · 39.42 |
| q5_high_value_customers | 44.20 · 1.39 | 0.08 · 386.75 | 5.12 · 7.49 |
| q6_store_category_mix | 180.26 · 2.78 | 0.19 · 117.15 | 19.83 · 10.11 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 110.51 · 72.70 | 0.19 · 5832.70 | 13.81 · 133.12 |
| q2_category_rank | 55.84 · 46.59 | 0.15 · 29587.57 | 7.23 · 190.46 |
| q3_top_products | 113.10 · 49.66 | 0.29 · 1556.48 | 13.60 · 121.86 |
| q4_segment_discount_rollup | 111.54 · 47.62 | 0.24 · 7667.71 | 14.27 · 323.58 |
| q5_high_value_customers | 55.89 · 49.66 | 0.12 · 1785.86 | 7.20 · 103.42 |
| q6_store_category_mix | 225.40 · 52.73 | 0.54 · 630.78 | 27.82 · 99.33 |



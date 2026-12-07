# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47932833662/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,193.07 | 5.75 | 358.58 | **8.90×** |
| mixed/8 | 7,342.32 | 10.42 | 522.82 | **14.04×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 532.77 · 0.28 | 0.94 · 109.46 | 61.53 · 9.86 |
| s2_category | 266.02 · 0.31 | 0.48 · 1262.34 | 30.17 · 16.25 |
| s3_top_products | 533.38 · 0.89 | 1.01 · 58.51 | 58.44 · 5.57 |
| s4_segment_discount | 534.27 · 0.44 | 0.94 · 117.76 | 59.33 · 9.34 |
| s5_high_value_customers | 265.88 · 1.29 | 0.57 · 136.25 | 30.37 · 8.00 |
| s6_store_category_mix | 1060.75 · 0.65 | 1.80 · 33.28 | 119.17 · 8.13 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1226.56 · 2.78 | 1.63 · 1096.48 | 87.94 · 40.45 |
| s2_category | 610.40 · 2.78 | 0.79 · 7012.35 | 44.00 · 51.71 |
| s3_top_products | 1228.56 · 3.10 | 1.61 · 368.94 | 87.58 · 20.22 |
| s4_segment_discount | 1222.61 · 3.10 | 1.71 · 745.47 | 86.88 · 40.45 |
| s5_high_value_customers | 613.43 · 3.55 | 1.02 · 852.77 | 43.24 · 32.51 |
| s6_store_category_mix | 2442.59 · 3.62 | 3.49 · 174.08 | 172.31 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47932833662/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 520.01 | 0.93 | 59.11 | **8.80×** |
| mixed/8 | 689.06 | 1.45 | 84.83 | **8.12×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 87.62 · 7.74 | 0.15 · 1001.71 | 10.13 · 21.25 |
| q2_category_rank | 43.25 · 0.63 | 0.08 · 6488.06 | 4.97 · 82.94 |
| q3_top_products | 88.07 · 1.94 | 0.17 · 239.15 | 9.51 · 17.15 |
| q4_segment_discount_rollup | 87.37 · 0.87 | 0.13 · 1261.57 | 9.93 · 40.45 |
| q5_high_value_customers | 43.50 · 1.74 | 0.05 · 393.47 | 4.97 · 7.87 |
| q6_store_category_mix | 174.30 · 2.03 | 0.30 · 117.32 | 19.43 · 10.62 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.00 · 55.81 | 0.27 · 6606.29 | 14.15 · 133.12 |
| q2_category_rank | 56.77 · 30.46 | 0.10 · 32768.00 | 6.89 · 202.75 |
| q3_top_products | 115.29 · 31.49 | 0.23 · 2699.33 | 14.20 · 121.86 |
| q4_segment_discount_rollup | 114.17 · 30.46 | 0.31 · 9306.11 | 13.94 · 323.58 |
| q5_high_value_customers | 58.02 · 31.49 | 0.10 · 2457.60 | 7.06 · 105.47 |
| q6_store_category_mix | 229.97 · 34.30 | 0.45 · 1392.64 | 28.46 · 95.23 |



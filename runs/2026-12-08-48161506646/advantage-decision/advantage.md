# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48161506646/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,895.52 | 5.60 | 343.88 | **8.42×** |
| mixed/8 | 6,593.68 | 9.65 | 510.55 | **12.91×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 477.00 · 0.35 | 0.95 · 110.79 | 58.03 · 10.62 |
| s2_category | 242.92 · 0.43 | 0.48 · 1281.47 | 28.90 · 16.64 |
| s3_top_products | 483.19 · 1.07 | 1.03 · 60.47 | 58.02 · 5.57 |
| s4_segment_discount | 480.30 · 0.58 | 0.95 · 121.72 | 57.16 · 10.11 |
| s5_high_value_customers | 242.21 · 1.46 | 0.38 · 137.22 | 29.90 · 8.83 |
| s6_store_category_mix | 965.92 · 0.82 | 2.04 · 34.09 | 113.56 · 9.09 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1103.41 · 3.74 | 1.48 · 696.32 | 84.32 · 41.47 |
| s2_category | 550.90 · 3.74 | 0.86 · 7274.49 | 41.99 · 52.73 |
| s3_top_products | 1101.13 · 4.00 | 1.76 · 348.16 | 83.62 · 20.22 |
| s4_segment_discount | 1097.68 · 3.94 | 1.55 · 1228.80 | 86.30 · 40.45 |
| s5_high_value_customers | 555.53 · 4.42 | 0.91 · 942.08 | 42.29 · 33.28 |
| s6_store_category_mix | 2193.01 · 4.67 | 3.29 · 178.18 | 170.29 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48161506646/attempts/2

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 549.42 | 1.01 | 60.37 | **9.10×** |
| mixed/8 | 698.73 | 1.38 | 85.17 | **8.20×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 89.55 · 7.74 | 0.21 · 1040.38 | 10.53 · 20.22 |
| q2_category_rank | 45.67 · 0.57 | 0.08 · 6457.72 | 5.30 · 78.85 |
| q3_top_products | 91.28 · 1.84 | 0.19 · 235.52 | 10.25 · 14.97 |
| q4_segment_discount_rollup | 92.22 · 0.78 | 0.10 · 1281.02 | 9.88 · 40.45 |
| q5_high_value_customers | 44.40 · 1.68 | 0.15 · 388.95 | 4.95 · 7.87 |
| q6_store_category_mix | 182.25 · 1.84 | 0.39 · 116.94 | 20.38 · 10.11 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 116.17 · 59.90 | 0.24 · 4915.20 | 14.12 · 133.12 |
| q2_category_rank | 58.54 · 47.62 | 0.15 · 33292.29 | 7.21 · 198.66 |
| q3_top_products | 117.48 · 47.62 | 0.24 · 1556.48 | 13.98 · 123.90 |
| q4_segment_discount_rollup | 116.22 · 46.59 | 0.19 · 7536.64 | 14.44 · 315.39 |
| q5_high_value_customers | 58.69 · 35.33 | 0.09 · 2518.65 | 7.01 · 111.61 |
| q6_store_category_mix | 231.62 · 48.64 | 0.39 · 745.47 | 28.13 · 93.18 |

- Campaign is outside this CI run/attempt/checkout: run_attempt

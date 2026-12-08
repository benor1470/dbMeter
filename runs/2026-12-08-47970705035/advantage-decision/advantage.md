# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47970705035/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,117.58 | 5.57 | 351.14 | **8.88×** |
| mixed/8 | 7,251.14 | 10.07 | 508.42 | **14.26×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 522.58 · 0.33 | 1.00 · 111.61 | 57.92 · 10.62 |
| s2_category | 259.98 · 0.22 | 0.49 · 1281.32 | 29.12 · 15.49 |
| s3_top_products | 519.22 · 1.00 | 0.95 · 59.58 | 57.98 · 5.44 |
| s4_segment_discount | 517.93 · 0.52 | 0.95 · 121.34 | 58.69 · 10.11 |
| s5_high_value_customers | 261.77 · 1.36 | 0.41 · 137.22 | 29.58 · 8.57 |
| s6_store_category_mix | 1036.10 · 0.74 | 1.84 · 33.28 | 118.49 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1204.03 · 2.78 | 1.64 · 1163.26 | 84.61 · 41.47 |
| s2_category | 602.26 · 2.85 | 0.78 · 7012.35 | 42.60 · 51.71 |
| s3_top_products | 1206.96 · 3.10 | 1.68 · 430.08 | 83.13 · 20.22 |
| s4_segment_discount | 1209.41 · 3.10 | 1.67 · 1228.80 | 84.26 · 40.45 |
| s5_high_value_customers | 604.51 · 3.55 | 0.89 · 891.18 | 42.03 · 33.28 |
| s6_store_category_mix | 2423.97 · 3.62 | 3.49 · 206.85 | 171.47 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47970705035/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 569.00 | 1.14 | 60.91 | **9.34×** |
| mixed/8 | 719.48 | 1.61 | 85.17 | **8.45×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 93.78 · 7.36 | 0.25 · 986.64 | 10.53 · 19.20 |
| q2_category_rank | 48.12 · 0.43 | 0.07 · 6440.23 | 5.48 · 74.75 |
| q3_top_products | 96.29 · 1.58 | 0.21 · 234.74 | 9.63 · 13.95 |
| q4_segment_discount_rollup | 94.88 · 0.60 | 0.15 · 1261.57 | 10.20 · 38.40 |
| q5_high_value_customers | 46.98 · 1.36 | 0.10 · 380.93 | 5.07 · 7.36 |
| q6_store_category_mix | 189.98 · 1.61 | 0.36 · 115.71 | 20.56 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 120.75 · 70.66 | 0.25 · 5570.56 | 14.31 · 130.05 |
| q2_category_rank | 60.29 · 47.62 | 0.10 · 30146.56 | 7.03 · 202.75 |
| q3_top_products | 119.18 · 49.66 | 0.35 · 2785.28 | 14.72 · 121.86 |
| q4_segment_discount_rollup | 121.31 · 48.64 | 0.37 · 7775.45 | 14.47 · 315.39 |
| q5_high_value_customers | 59.07 · 48.64 | 0.16 · 1680.66 | 7.10 · 103.42 |
| q6_store_category_mix | 239.29 · 52.73 | 0.50 · 1327.10 | 27.68 · 93.18 |



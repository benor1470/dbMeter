# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48178394994/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,975.55 | 4.95 | 363.88 | **8.18×** |
| mixed/8 | 6,813.61 | 9.69 | 534.75 | **12.74×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 499.72 · 0.27 | 0.79 · 107.52 | 61.09 · 9.60 |
| s2_category | 248.32 · 0.33 | 0.54 · 1261.57 | 29.71 · 15.74 |
| s3_top_products | 497.99 · 0.94 | 0.95 · 57.85 | 60.59 · 5.44 |
| s4_segment_discount | 495.44 · 0.50 | 0.82 · 119.35 | 60.41 · 9.34 |
| s5_high_value_customers | 248.78 · 1.26 | 0.44 · 135.92 | 29.45 · 8.13 |
| s6_store_category_mix | 994.37 · 0.71 | 1.62 · 32.51 | 122.31 · 8.32 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1133.50 · 2.78 | 1.72 · 1064.96 | 88.84 · 39.42 |
| s2_category | 567.20 · 2.72 | 0.88 · 6750.21 | 43.56 · 51.71 |
| s3_top_products | 1137.75 · 3.04 | 1.75 · 389.12 | 89.19 · 20.22 |
| s4_segment_discount | 1132.46 · 2.98 | 1.47 · 1123.72 | 89.33 · 39.42 |
| s5_high_value_customers | 568.15 · 3.49 | 0.79 · 804.79 | 44.51 · 32.51 |
| s6_store_category_mix | 2274.56 · 3.62 | 3.37 · 182.27 | 178.89 · 32.51 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48178394994/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 557.20 | 1.11 | 62.23 | **8.95×** |
| mixed/8 | 716.14 | 1.37 | 85.49 | **8.38×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 92.16 · 7.49 | 0.20 · 991.23 | 10.53 · 20.73 |
| q2_category_rank | 46.80 · 0.48 | 0.07 · 6485.72 | 4.85 · 80.89 |
| q3_top_products | 93.56 · 1.71 | 0.20 · 238.80 | 10.50 · 16.00 |
| q4_segment_discount_rollup | 93.31 · 0.65 | 0.17 · 1261.57 | 9.95 · 41.47 |
| q5_high_value_customers | 46.32 · 1.49 | 0.14 · 387.37 | 5.47 · 11.90 |
| q6_store_category_mix | 185.38 · 1.68 | 0.36 · 115.71 | 19.98 · 10.11 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 118.60 · 53.76 | 0.21 · 5832.70 | 14.13 · 137.22 |
| q2_category_rank | 60.74 · 30.46 | 0.16 · 29372.35 | 7.37 · 198.66 |
| q3_top_products | 119.54 · 29.95 | 0.26 · 1126.88 | 14.03 · 119.81 |
| q4_segment_discount_rollup | 119.83 · 29.95 | 0.26 · 7217.95 | 14.16 · 315.39 |
| q5_high_value_customers | 60.11 · 29.95 | 0.09 · 1720.32 | 7.33 · 109.57 |
| q6_store_category_mix | 237.71 · 33.28 | 0.46 · 675.13 | 28.39 · 95.23 |



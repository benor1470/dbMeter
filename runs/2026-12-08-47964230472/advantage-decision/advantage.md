# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47964230472/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,209.65 | 5.56 | 360.10 | **8.91×** |
| mixed/8 | 7,371.11 | 10.24 | 527.26 | **13.98×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 537.58 · 0.23 | 0.84 · 109.49 | 59.68 · 9.86 |
| s2_category | 268.18 · 0.35 | 0.49 · 1261.57 | 30.50 · 16.64 |
| s3_top_products | 532.62 · 0.92 | 1.00 · 57.85 | 60.41 · 5.44 |
| s4_segment_discount | 538.52 · 0.47 | 1.00 · 117.76 | 59.44 · 9.60 |
| s5_high_value_customers | 267.00 · 1.29 | 0.41 · 137.22 | 30.77 · 8.32 |
| s6_store_category_mix | 1065.75 · 0.63 | 1.92 · 32.00 | 120.17 · 8.32 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1229.78 · 2.85 | 1.50 · 973.88 | 87.41 · 40.45 |
| s2_category | 616.02 · 2.85 | 0.85 · 6982.85 | 43.83 · 50.69 |
| s3_top_products | 1229.11 · 3.17 | 1.71 · 532.48 | 89.38 · 19.20 |
| s4_segment_discount | 1235.91 · 3.10 | 1.70 · 1221.02 | 87.38 · 39.42 |
| s5_high_value_customers | 610.66 · 3.62 | 0.83 · 824.59 | 42.89 · 33.28 |
| s6_store_category_mix | 2450.24 · 3.62 | 3.46 · 202.75 | 175.58 · 33.28 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47964230472/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 569.72 | 1.21 | 63.09 | **9.03×** |
| mixed/8 | 731.11 | 1.81 | 84.35 | **8.67×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 94.53 · 7.23 | 0.20 · 988.97 | 10.55 · 18.69 |
| q2_category_rank | 47.30 · 0.43 | 0.07 · 6443.60 | 5.15 · 72.70 |
| q3_top_products | 94.83 · 1.55 | 0.30 · 234.57 | 10.13 · 13.95 |
| q4_segment_discount_rollup | 95.63 · 0.58 | 0.18 · 1261.57 | 10.50 · 37.38 |
| q5_high_value_customers | 46.75 · 1.36 | 0.08 · 379.99 | 5.27 · 6.97 |
| q6_store_category_mix | 189.73 · 1.55 | 0.43 · 115.71 | 21.25 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 122.42 · 70.66 | 0.26 · 4915.20 | 14.59 · 133.12 |
| q2_category_rank | 60.00 · 47.62 | 0.09 · 32768.00 | 7.68 · 198.66 |
| q3_top_products | 122.97 · 48.64 | 0.23 · 1554.62 | 14.04 · 119.81 |
| q4_segment_discount_rollup | 121.79 · 47.62 | 0.36 · 7274.49 | 14.47 · 315.39 |
| q5_high_value_customers | 61.14 · 48.64 | 0.15 · 1851.39 | 6.91 · 111.61 |
| q6_store_category_mix | 242.79 · 50.69 | 0.65 · 724.03 | 27.25 · 95.23 |



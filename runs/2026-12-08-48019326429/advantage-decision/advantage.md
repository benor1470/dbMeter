# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48019326429/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,755.30 | 4.49 | 327.33 | **8.42×** |
| mixed/8 | 6,561.63 | 8.15 | 447.82 | **14.65×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 457.38 · 0.51 | 0.62 · 156.75 | 54.83 · 10.88 |
| s2_category | 231.05 · 0.60 | 0.42 · 1425.41 | 27.10 · 14.46 |
| s3_top_products | 459.70 · 1.58 | 0.70 · 79.96 | 53.52 · 5.31 |
| s4_segment_discount | 461.11 · 0.82 | 0.73 · 157.69 | 55.55 · 10.88 |
| s5_high_value_customers | 230.61 · 1.81 | 0.37 · 180.95 | 27.73 · 8.13 |
| s6_store_category_mix | 919.23 · 0.92 | 1.53 · 45.08 | 108.73 · 8.57 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1096.75 · 3.17 | 1.49 · 1510.39 | 74.82 · 45.57 |
| s2_category | 544.57 · 3.23 | 0.62 · 8781.82 | 36.48 · 53.76 |
| s3_top_products | 1099.26 · 3.55 | 1.49 · 759.88 | 74.70 · 20.73 |
| s4_segment_discount | 1091.85 · 3.49 | 1.12 · 1753.09 | 74.34 · 44.54 |
| s5_high_value_customers | 543.72 · 4.06 | 0.63 · 1227.87 | 37.55 · 34.30 |
| s6_store_category_mix | 2185.54 · 4.06 | 2.50 · 282.62 | 149.37 · 36.35 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48019326429/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 558.02 | 0.84 | 61.90 | **9.02×** |
| mixed/8 | 721.38 | 1.74 | 85.67 | **8.42×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 94.24 · 7.23 | 0.16 · 991.23 | 10.36 · 18.69 |
| q2_category_rank | 47.91 · 0.46 | 0.08 · 6434.47 | 5.12 · 78.85 |
| q3_top_products | 93.27 · 1.61 | 0.17 · 235.52 | 10.80 · 14.97 |
| q4_segment_discount_rollup | 93.12 · 0.63 | 0.14 · 1283.87 | 10.25 · 39.42 |
| q5_high_value_customers | 46.10 · 1.39 | 0.05 · 379.96 | 5.16 · 6.21 |
| q6_store_category_mix | 183.28 · 1.65 | 0.27 · 115.71 | 20.45 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 118.61 · 70.66 | 0.33 · 6225.92 | 14.32 · 133.12 |
| q2_category_rank | 60.35 · 47.62 | 0.11 · 32768.00 | 7.08 · 194.56 |
| q3_top_products | 119.67 · 48.64 | 0.26 · 1548.23 | 13.99 · 123.90 |
| q4_segment_discount_rollup | 119.41 · 47.62 | 0.27 · 8464.35 | 14.52 · 315.39 |
| q5_high_value_customers | 58.95 · 48.64 | 0.12 · 2015.23 | 6.97 · 105.47 |
| q6_store_category_mix | 242.65 · 50.69 | 0.62 · 1056.52 | 28.84 · 93.18 |



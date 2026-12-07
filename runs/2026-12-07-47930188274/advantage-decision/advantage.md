# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47930188274/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,186.12 | 5.61 | 359.11 | **8.87×** |
| mixed/8 | 7,361.59 | 9.93 | 511.46 | **14.39×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 528.20 · 0.23 | 0.95 · 108.54 | 59.35 · 9.86 |
| s2_category | 265.15 · 0.31 | 0.48 · 1261.57 | 30.06 · 15.23 |
| s3_top_products | 528.98 · 0.94 | 0.95 · 57.85 | 60.55 · 5.44 |
| s4_segment_discount | 529.92 · 0.40 | 1.00 · 118.98 | 58.90 · 9.60 |
| s5_high_value_customers | 266.90 · 1.29 | 0.45 · 135.55 | 29.92 · 8.32 |
| s6_store_category_mix | 1061.17 · 0.69 | 1.87 · 32.51 | 119.91 · 8.57 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1221.63 · 3.10 | 1.39 · 1160.70 | 85.57 · 41.47 |
| s2_category | 613.70 · 3.10 | 0.87 · 6963.14 | 41.99 · 52.73 |
| s3_top_products | 1223.41 · 3.36 | 1.76 · 347.53 | 85.87 · 20.22 |
| s4_segment_discount | 1228.85 · 3.36 | 1.60 · 843.77 | 85.25 · 41.47 |
| s5_high_value_customers | 611.80 · 3.87 | 0.88 · 778.24 | 42.28 · 32.51 |
| s6_store_category_mix | 2455.18 · 3.87 | 3.21 · 174.08 | 170.49 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47930188274/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 546.56 | 1.08 | 61.33 | **8.91×** |
| mixed/8 | 689.55 | 1.68 | 85.11 | **8.10×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 90.80 · 7.62 | 0.16 · 1001.82 | 10.01 · 20.73 |
| q2_category_rank | 45.13 · 0.57 | 0.07 · 6484.36 | 4.90 · 80.89 |
| q3_top_products | 92.48 · 1.84 | 0.15 · 238.31 | 9.91 · 16.64 |
| q4_segment_discount_rollup | 90.23 · 0.79 | 0.21 · 1261.57 | 10.11 · 41.47 |
| q5_high_value_customers | 44.85 · 1.68 | 0.08 · 388.09 | 5.58 · 7.62 |
| q6_store_category_mix | 183.06 · 1.84 | 0.34 · 117.76 | 20.11 · 10.37 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 117.44 · 54.78 | 0.34 · 6566.04 | 13.71 · 133.12 |
| q2_category_rank | 56.86 · 33.28 | 0.09 · 35091.56 | 6.65 · 190.46 |
| q3_top_products | 114.14 · 45.57 | 0.27 · 2392.06 | 14.46 · 121.86 |
| q4_segment_discount_rollup | 113.59 · 44.54 | 0.28 · 8781.82 | 14.41 · 323.58 |
| q5_high_value_customers | 59.40 · 33.28 | 0.15 · 2565.95 | 7.00 · 105.47 |
| q6_store_category_mix | 231.57 · 35.33 | 0.57 · 1063.96 | 28.42 · 93.18 |



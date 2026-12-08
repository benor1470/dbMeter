# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47977542733/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,170.55 | 5.41 | 365.72 | **8.67×** |
| mixed/8 | 7,411.07 | 10.01 | 524.02 | **14.14×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 530.32 · 0.26 | 0.90 · 110.71 | 60.57 · 10.11 |
| s2_category | 265.80 · 0.36 | 0.50 · 1261.57 | 30.88 · 14.72 |
| s3_top_products | 528.43 · 0.97 | 1.00 · 58.49 | 60.71 · 5.44 |
| s4_segment_discount | 530.63 · 0.46 | 0.88 · 119.26 | 59.74 · 9.60 |
| s5_high_value_customers | 264.28 · 1.29 | 0.41 · 135.72 | 30.70 · 8.00 |
| s6_store_category_mix | 1056.52 · 0.66 | 1.68 · 33.28 | 122.83 · 8.32 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1240.38 · 3.17 | 1.62 · 696.32 | 86.06 · 40.45 |
| s2_category | 616.17 · 3.23 | 0.80 · 7012.35 | 44.18 · 50.69 |
| s3_top_products | 1230.63 · 3.42 | 1.74 · 356.35 | 87.16 · 19.71 |
| s4_segment_discount | 1238.68 · 3.42 | 1.79 · 1064.96 | 88.79 · 39.42 |
| s5_high_value_customers | 615.95 · 3.87 | 0.81 · 826.56 | 43.61 · 31.49 |
| s6_store_category_mix | 2471.58 · 3.94 | 3.12 · 198.66 | 174.42 · 33.28 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47977542733/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 364.05 | 0.39 | 38.43 | **9.47×** |
| mixed/8 | 484.64 | 0.73 | 49.38 | **9.81×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 60.21 · 10.62 | 0.10 · 1780.56 | 6.22 · 33.28 |
| q2_category_rank | 31.02 · 0.92 | 0.06 · 9568.25 | 3.40 · 84.99 |
| q3_top_products | 60.63 · 3.17 | 0.10 · 397.31 | 6.43 · 22.78 |
| q4_segment_discount_rollup | 61.69 · 1.23 | 0.05 · 2169.47 | 6.33 · 82.94 |
| q5_high_value_customers | 30.55 · 2.59 | 0.03 · 568.09 | 3.05 · 7.36 |
| q6_store_category_mix | 123.55 · 3.17 | 0.15 · 186.37 | 12.72 · 12.41 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 80.89 · 99.33 | 0.11 · 7667.71 | 8.12 · 231.42 |
| q2_category_rank | 41.27 · 70.66 | 0.08 · 48758.78 | 4.22 · 323.58 |
| q3_top_products | 81.48 · 68.61 | 0.10 · 1714.67 | 8.40 · 206.85 |
| q4_segment_discount_rollup | 82.14 · 66.56 | 0.12 · 12658.93 | 8.02 · 581.63 |
| q5_high_value_customers | 40.19 · 68.61 | 0.05 · 2785.28 | 4.11 · 186.37 |
| q6_store_category_mix | 161.72 · 72.70 | 0.23 · 871.26 | 16.45 · 157.69 |



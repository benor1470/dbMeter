# Proven significant RAMSQL advantage

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 7,340.27 | 98.31 | 144.74 | **50.72×** |
| s100000_topn/8 | 18,632.12 | 216.26 | 380.77 | **48.93×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 13,479.97 | 480.04 | 2,642.33 | **5.10×** |
| s100000_filter/8 | 32,397.69 | 1,033.73 | 5,385.01 | **6.02×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 123,170.00 | 21,784.18 | 852.90 | **5.65×** |
| s1000000_pk/8 | 548,868.47 | 77,590.93 | 1,218.01 | **7.07×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 110,957.43 | 13,092.28 | 1,655.01 | **8.48×** |
| s100000_pk/8 | 470,094.23 | 59,851.00 | 3,290.81 | **7.85×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,404.17 | 44.42 | 719.83 | **3.34×** |
| s1000000_filter/8 | 3,941.29 | 59.48 | 1,026.40 | **3.84×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,144.50 | 17.24 | 13.11 | **66.37×** |
| s1000000_topn/8 | 2,499.28 | 19.99 | 35.60 | **70.20×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,803.95 | 3.31 | 255.35 | **7.06×** |
| mixed/8 | 4,455.40 | 5.88 | 341.58 | **13.04×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 300.94 · 0.22 | 0.54 · 193.24 | 43.27 · 12.16 |
| s2_category | 150.33 · 0.28 | 0.33 · 1884.16 | 21.62 · 18.18 |
| s3_top_products | 301.69 · 1.58 | 0.58 · 96.26 | 41.58 · 5.57 |
| s4_segment_discount | 299.65 · 0.78 | 0.55 · 202.75 | 42.98 · 12.93 |
| s5_high_value_customers | 148.45 · 2.00 | 0.33 · 214.89 | 20.90 · 8.83 |
| s6_store_category_mix | 602.84 · 1.39 | 1.07 · 52.39 | 85.17 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 742.99 · 4.00 | 0.94 · 1934.41 | 56.73 · 55.81 |
| s2_category | 373.34 · 4.00 | 0.46 · 12448.68 | 29.41 · 66.56 |
| s3_top_products | 744.71 · 4.42 | 0.95 · 696.18 | 57.49 · 24.83 |
| s4_segment_discount | 742.93 · 4.42 | 1.04 · 1387.53 | 55.96 · 58.88 |
| s5_high_value_customers | 370.30 · 5.05 | 0.47 · 1288.73 | 29.06 · 41.47 |
| s6_store_category_mix | 1475.58 · 5.31 | 2.07 · 364.54 | 114.20 · 45.57 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52505479171/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 551.14 | 0.87 | 68.79 | **8.01×** |
| mixed/8 | 701.51 | 1.62 | 92.64 | **7.57×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 91.42 · 9.34 | 0.17 · 991.23 | 11.25 · 19.71 |
| q2_category_rank | 46.25 · 0.85 | 0.10 · 5569.90 | 5.43 · 57.85 |
| q3_top_products | 92.07 · 2.27 | 0.13 · 239.62 | 11.10 · 15.23 |
| q4_segment_discount_rollup | 91.68 · 1.04 | 0.13 · 1574.03 | 11.71 · 45.57 |
| q5_high_value_customers | 45.32 · 1.97 | 0.08 · 380.44 | 5.77 · 7.74 |
| q6_store_category_mix | 184.41 · 3.68 | 0.28 · 113.44 | 23.46 · 10.37 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 119.14 · 56.83 | 0.23 · 4332.82 | 16.09 · 121.86 |
| q2_category_rank | 59.03 · 36.35 | 0.13 · 32649.12 | 7.58 · 165.89 |
| q3_top_products | 117.01 · 35.33 | 0.30 · 1053.97 | 15.31 · 107.52 |
| q4_segment_discount_rollup | 118.44 · 36.35 | 0.26 · 9830.40 | 15.46 · 307.20 |
| q5_high_value_customers | 58.58 · 37.38 | 0.15 · 4161.15 | 7.76 · 103.42 |
| q6_store_category_mix | 235.48 · 42.49 | 0.62 · 754.83 | 30.50 · 91.14 |



# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,594.49 | 62.22 | 528.39 | **4.91×** |
| s1000000_filter/8 | 4,033.95 | 79.13 | 700.64 | **5.76×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 45,166.47 | 30,485.85 | 2,421.43 | 1.48× |
| s100000_pk/8 | 181,523.19 | 139,051.77 | 4,901.00 | 1.31× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 11,964.98 | 420.81 | 2,219.30 | **5.39×** |
| s100000_filter/8 | 27,023.70 | 921.74 | 4,179.44 | **6.47×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 84,098.97 | 32,266.15 | 998.10 | **2.61×** |
| s1000000_pk/8 | 313,305.37 | 183,456.65 | 1,485.22 | 1.71× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,520.22 | 23.12 | 15.20 | **65.75×** |
| s1000000_topn/8 | 3,520.79 | 27.57 | 40.97 | **85.95×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,245.53 | 150.76 | 163.60 | **80.96×** |
| s100000_topn/8 | 35,480.58 | 368.53 | 427.03 | **83.09×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,969.33 | 4.17 | 258.77 | **7.61×** |
| mixed/8 | 4,834.26 | 6.01 | 342.67 | **14.11×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 328.18 · 0.74 | 0.68 · 189.55 | 43.02 · 12.16 |
| s2_category | 164.37 · 0.87 | 0.28 · 1884.16 | 21.13 · 17.66 |
| s3_top_products | 326.88 · 2.00 | 0.75 · 96.98 | 43.55 · 5.57 |
| s4_segment_discount | 330.02 · 1.14 | 0.63 · 198.26 | 43.51 · 13.18 |
| s5_high_value_customers | 164.60 · 2.33 | 0.24 · 215.04 | 21.02 · 8.83 |
| s6_store_category_mix | 655.28 · 1.33 | 1.33 · 51.71 | 86.53 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 806.66 · 4.54 | 1.01 · 1291.15 | 57.35 · 55.81 |
| s2_category | 402.06 · 4.54 | 0.43 · 11927.55 | 28.40 · 66.56 |
| s3_top_products | 807.13 · 4.93 | 1.14 · 875.57 | 56.96 · 25.86 |
| s4_segment_discount | 805.14 · 4.93 | 0.95 · 1812.64 | 57.06 · 57.85 |
| s5_high_value_customers | 398.41 · 5.44 | 0.66 · 1359.87 | 27.88 · 40.45 |
| s6_store_category_mix | 1616.20 · 5.70 | 2.03 · 290.81 | 114.66 · 45.57 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48777428198/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 371.00 | 0.45 | 37.68 | **9.85×** |
| mixed/8 | 498.19 | 0.97 | 47.35 | **10.52×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 61.09 · 11.13 | 0.05 · 1720.32 | 6.52 · 32.51 |
| q2_category_rank | 30.62 · 1.04 | 0.07 · 9568.25 | 3.32 · 84.99 |
| q3_top_products | 61.87 · 3.36 | 0.10 · 411.15 | 6.43 · 22.27 |
| q4_segment_discount_rollup | 62.29 · 1.39 | 0.07 · 2457.60 | 6.38 · 82.94 |
| q5_high_value_customers | 30.68 · 2.59 | 0.05 · 580.54 | 2.98 · 7.74 |
| q6_store_category_mix | 125.99 · 3.17 | 0.22 · 186.37 | 12.68 · 12.41 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 82.51 · 91.14 | 0.15 · 8166.19 | 8.09 · 239.62 |
| q2_category_rank | 41.24 · 64.00 | 0.06 · 52953.09 | 3.83 · 307.20 |
| q3_top_products | 82.98 · 66.56 | 0.16 · 2499.52 | 7.79 · 202.75 |
| q4_segment_discount_rollup | 83.02 · 56.83 | 0.16 · 12713.98 | 8.29 · 581.63 |
| q5_high_value_customers | 41.62 · 60.93 | 0.07 · 2427.94 | 3.90 · 186.37 |
| q6_store_category_mix | 165.54 · 68.61 | 0.41 · 874.23 | 15.54 · 165.89 |



# Proven significant RAMSQL advantage

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,319.66 | 62.01 | 512.61 | **4.53×** |
| s1000000_filter/8 | 3,999.22 | 79.49 | 685.25 | **5.84×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 238,834.62 | 35,949.88 | 2,616.93 | **6.64×** |
| s100000_pk/8 | 934,324.13 | 196,614.10 | 4,561.78 | **4.75×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 9,532.75 | 327.99 | 2,156.09 | **4.42×** |
| s100000_filter/8 | 23,855.47 | 708.79 | 4,247.08 | **5.62×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 170,688.32 | 18,802.38 | 700.89 | **9.08×** |
| s1000000_pk/8 | 623,796.78 | 98,878.58 | 983.63 | **6.31×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,890.17 | 28.79 | 14.18 | **65.66×** |
| s1000000_topn/8 | 4,592.98 | 34.05 | 37.91 | **121.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 15,179.17 | 153.46 | 161.19 | **94.17×** |
| s100000_topn/8 | 35,013.33 | 366.60 | 427.61 | **81.88×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,650.35 | 6.06 | 350.46 | **7.56×** |
| mixed/8 | 6,883.21 | 9.96 | 512.98 | **13.42×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 443.93 · 0.32 | 1.02 · 109.57 | 58.22 · 10.37 |
| s2_category | 220.32 · 0.50 | 0.46 · 1261.57 | 29.10 · 15.49 |
| s3_top_products | 439.73 · 1.17 | 0.99 · 59.52 | 57.05 · 5.44 |
| s4_segment_discount | 442.55 · 0.61 | 1.07 · 119.81 | 59.88 · 9.86 |
| s5_high_value_customers | 221.38 · 1.52 | 0.53 · 136.06 | 28.40 · 8.57 |
| s6_store_category_mix | 886.18 · 1.04 | 1.97 · 33.28 | 115.29 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1149.54 · 2.46 | 1.78 · 1228.80 | 84.67 · 41.47 |
| s2_category | 575.89 · 2.46 | 0.78 · 7405.57 | 43.18 · 50.69 |
| s3_top_products | 1152.09 · 2.78 | 1.86 · 565.25 | 86.36 · 20.22 |
| s4_segment_discount | 1149.73 · 2.72 | 1.68 · 1261.57 | 84.04 · 39.42 |
| s5_high_value_customers | 574.25 · 3.23 | 0.80 · 860.16 | 42.95 · 32.00 |
| s6_store_category_mix | 2292.20 · 3.42 | 3.21 · 227.33 | 171.73 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49245286829/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 527.27 | 1.08 | 57.87 | **9.11×** |
| mixed/8 | 643.78 | 1.77 | 83.15 | **7.74×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 86.79 · 9.09 | 0.11 · 1007.62 | 10.08 · 22.27 |
| q2_category_rank | 44.32 · 0.58 | 0.08 · 6538.73 | 5.08 · 80.89 |
| q3_top_products | 87.67 · 1.68 | 0.23 · 239.62 | 9.19 · 18.69 |
| q4_segment_discount_rollup | 86.23 · 0.55 | 0.19 · 1294.34 | 9.63 · 44.54 |
| q5_high_value_customers | 44.25 · 1.39 | 0.06 · 405.50 | 4.73 · 7.74 |
| q6_store_category_mix | 175.85 · 2.78 | 0.38 · 117.76 | 18.71 · 10.62 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 105.83 · 70.66 | 0.25 · 5046.27 | 14.05 · 133.12 |
| q2_category_rank | 53.10 · 46.59 | 0.11 · 30503.13 | 7.36 · 206.85 |
| q3_top_products | 106.84 · 49.66 | 0.31 · 1095.93 | 13.19 · 121.86 |
| q4_segment_discount_rollup | 107.61 · 48.64 | 0.28 · 8921.00 | 13.84 · 323.58 |
| q5_high_value_customers | 53.08 · 49.66 | 0.08 · 2073.87 | 6.76 · 107.52 |
| q6_store_category_mix | 214.68 · 52.73 | 0.63 · 679.93 | 28.38 · 99.33 |



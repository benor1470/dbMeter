# Proven significant RAMSQL advantage

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,747.18 | 153.48 | 171.43 | **80.19×** |
| s100000_topn/8 | 38,512.52 | 370.12 | 446.85 | **86.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 6,857.03 | 261.25 | 1,726.15 | **3.97×** |
| s100000_filter/8 | 18,191.18 | 538.93 | 3,507.74 | **5.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 230,926.57 | 33,233.81 | 981.68 | **6.95×** |
| s1000000_pk/8 | 864,097.32 | 184,395.50 | 1,454.72 | **4.69×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 225,818.38 | 34,659.83 | 2,409.22 | **6.52×** |
| s100000_pk/8 | 641,798.28 | 192,159.16 | 4,274.52 | **3.34×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 3,067.90 | 52.47 | 893.88 | **3.43×** |
| s1000000_filter/8 | 4,952.92 | 77.09 | 1,323.16 | **3.74×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,136.76 | 17.28 | 13.03 | **65.80×** |
| s1000000_topn/8 | 2,650.37 | 19.91 | 35.01 | **75.70×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 4,061.00 | 6.68 | 455.43 | **8.92×** |
| mixed/8 | 8,566.21 | 9.30 | 650.06 | **13.18×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 674.53 · 0.17 | 1.20 · 125.95 | 76.12 · 9.60 |
| s2_category | 337.75 · 0.19 | 0.51 · 1064.96 | 37.45 · 12.93 |
| s3_top_products | 676.40 · 0.98 | 1.12 · 74.25 | 75.43 · 3.55 |
| s4_segment_discount | 684.32 · 0.37 | 1.17 · 140.78 | 76.23 · 9.60 |
| s5_high_value_customers | 337.67 · 1.17 | 0.54 · 129.66 | 38.38 · 8.00 |
| s6_store_category_mix | 1350.33 · 0.60 | 2.26 · 46.59 | 152.13 · 8.13 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1426.19 · 2.21 | 1.80 · 679.93 | 108.29 · 33.28 |
| s2_category | 711.20 · 2.27 | 0.87 · 6963.38 | 53.96 · 38.40 |
| s3_top_products | 1427.93 · 2.40 | 1.63 · 454.65 | 107.50 · 16.25 |
| s4_segment_discount | 1429.73 · 2.46 | 1.42 · 1228.80 | 109.92 · 33.28 |
| s5_high_value_customers | 711.60 · 2.78 | 1.04 · 901.95 | 54.64 · 26.88 |
| s6_store_category_mix | 2863.89 · 2.91 | 3.10 · 198.66 | 216.23 · 27.90 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48012762482/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 545.39 | 1.22 | 60.85 | **8.96×** |
| mixed/8 | 704.38 | 1.45 | 85.53 | **8.24×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 92.63 · 7.62 | 0.22 · 1001.03 | 10.18 · 19.20 |
| q2_category_rank | 44.83 · 0.55 | 0.05 · 6488.06 | 5.05 · 80.89 |
| q3_top_products | 89.83 · 1.81 | 0.16 · 239.62 | 10.28 · 15.49 |
| q4_segment_discount_rollup | 91.59 · 0.74 | 0.16 · 1261.57 | 10.77 · 40.45 |
| q5_high_value_customers | 45.18 · 1.61 | 0.13 · 388.32 | 4.93 · 8.00 |
| q6_store_category_mix | 179.65 · 1.77 | 0.36 · 117.26 | 19.88 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 116.32 · 68.61 | 0.24 · 6488.06 | 14.35 · 130.05 |
| q2_category_rank | 58.63 · 47.62 | 0.15 · 31719.42 | 7.37 · 210.94 |
| q3_top_products | 117.66 · 47.62 | 0.19 · 1586.66 | 14.25 · 121.86 |
| q4_segment_discount_rollup | 117.94 · 46.59 | 0.24 · 8781.82 | 13.95 · 315.39 |
| q5_high_value_customers | 58.57 · 47.62 | 0.06 · 1744.99 | 7.41 · 103.42 |
| q6_store_category_mix | 235.57 · 50.69 | 0.55 · 745.47 | 29.15 · 95.23 |



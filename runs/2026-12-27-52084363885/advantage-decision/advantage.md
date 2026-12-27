# Proven significant RAMSQL advantage

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,337.80 | 63.05 | 493.85 | **4.73×** |
| s1000000_filter/8 | 3,883.24 | 80.83 | 674.02 | **5.76×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 235,116.63 | 34,052.08 | 2,346.12 | **6.90×** |
| s100000_pk/8 | 912,712.40 | 185,217.80 | 4,308.66 | **4.93×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 6,729.00 | 261.57 | 1,776.83 | **3.79×** |
| s100000_filter/8 | 17,429.78 | 546.24 | 3,519.81 | **4.95×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 237,259.63 | 34,311.53 | 1,023.98 | **6.91×** |
| s1000000_pk/8 | 874,512.07 | 187,884.32 | 1,501.14 | **4.65×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,392.44 | 16.93 | 12.57 | **82.24×** |
| s1000000_topn/8 | 2,971.04 | 17.98 | 32.22 | **92.22×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 14,167.10 | 162.81 | 165.36 | **85.68×** |
| s100000_topn/8 | 36,968.57 | 386.38 | 432.48 | **85.48×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,239.13 | 5.54 | 433.48 | **7.47×** |
| mixed/8 | 7,844.04 | 9.03 | 624.49 | **12.56×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 534.27 · 0.13 | 0.85 · 133.12 | 72.18 · 9.86 |
| s2_category | 267.77 · 0.20 | 0.53 · 1097.73 | 36.27 · 13.44 |
| s3_top_products | 546.32 · 1.04 | 0.80 · 86.61 | 71.13 · 5.44 |
| s4_segment_discount | 539.92 · 0.40 | 0.97 · 227.33 | 72.73 · 9.60 |
| s5_high_value_customers | 270.58 · 1.17 | 0.48 · 153.60 | 36.83 · 7.87 |
| s6_store_category_mix | 1080.28 · 0.98 | 1.78 · 42.49 | 146.83 · 8.32 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1311.68 · 2.21 | 1.33 · 1116.07 | 103.17 · 34.30 |
| s2_category | 651.50 · 2.21 | 0.88 · 7753.35 | 53.23 · 40.45 |
| s3_top_products | 1311.30 · 2.46 | 1.88 · 389.12 | 102.77 · 16.64 |
| s4_segment_discount | 1302.52 · 2.46 | 1.33 · 1684.93 | 104.81 · 34.30 |
| s5_high_value_customers | 650.85 · 2.91 | 0.76 · 1097.73 | 51.76 · 27.90 |
| s6_store_category_mix | 2613.20 · 3.10 | 3.08 · 190.46 | 206.39 · 28.93 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52084363885/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 451.25 | 0.66 | 49.91 | **9.04×** |
| mixed/8 | 565.11 | 1.14 | 65.15 | **8.67×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 73.52 · 11.65 | 0.10 · 1294.34 | 8.44 · 24.83 |
| q2_category_rank | 37.23 · 0.95 | 0.08 · 7233.55 | 3.90 · 72.70 |
| q3_top_products | 75.58 · 2.72 | 0.08 · 315.39 | 8.51 · 19.20 |
| q4_segment_discount_rollup | 74.48 · 1.17 | 0.13 · 2034.35 | 7.93 · 58.88 |
| q5_high_value_customers | 36.86 · 2.03 | 0.05 · 494.90 | 4.03 · 12.16 |
| q6_store_category_mix | 149.50 · 3.74 | 0.30 · 145.41 | 16.95 · 10.88 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 94.70 · 87.04 | 0.18 · 7266.10 | 10.82 · 178.18 |
| q2_category_rank | 47.33 · 62.98 | 0.10 · 36175.87 | 5.57 · 247.81 |
| q3_top_products | 92.14 · 62.98 | 0.18 · 1556.48 | 10.94 · 161.79 |
| q4_segment_discount_rollup | 94.52 · 64.00 | 0.19 · 11576.51 | 10.71 · 421.89 |
| q5_high_value_customers | 47.49 · 60.93 | 0.12 · 2183.26 | 5.40 · 141.31 |
| q6_store_category_mix | 188.94 · 66.56 | 0.37 · 925.70 | 21.75 · 121.86 |



# Proven significant RAMSQL advantage

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,800.20 | 201.14 | 198.68 | **68.61×** |
| s100000_topn/8 | 36,014.58 | 445.23 | 531.71 | **67.73×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 9,890.00 | 334.93 | 1,842.34 | **5.37×** |
| s100000_filter/8 | 20,869.52 | 728.51 | 3,692.24 | **5.65×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 154,669.26 | 20,027.58 | 781.48 | **7.72×** |
| s1000000_pk/8 | 600,509.72 | 122,162.33 | 1,156.65 | **4.92×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 128,139.73 | 23,033.70 | 1,917.77 | **5.56×** |
| s100000_pk/8 | 581,227.13 | 81,815.60 | 3,824.49 | **7.10×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,339.88 | 61.13 | 505.55 | **4.63×** |
| s1000000_filter/8 | 3,988.45 | 81.00 | 679.00 | **5.87×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,928.28 | 29.95 | 14.84 | **64.38×** |
| s1000000_topn/8 | 4,350.47 | 34.81 | 38.77 | **112.21×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,854.87 | 3.40 | 259.08 | **7.16×** |
| mixed/8 | 4,621.76 | 5.67 | 344.11 | **13.43×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 310.41 · 0.22 | 0.57 · 194.56 | 43.88 · 12.16 |
| s2_category | 155.91 · 0.28 | 0.33 · 1884.16 | 21.28 · 18.69 |
| s3_top_products | 306.74 · 1.55 | 0.73 · 95.23 | 44.07 · 4.29 |
| s4_segment_discount | 311.03 · 0.74 | 0.48 · 201.50 | 43.28 · 12.93 |
| s5_high_value_customers | 153.50 · 1.90 | 0.27 · 210.94 | 21.27 · 8.57 |
| s6_store_category_mix | 617.27 · 1.39 | 1.03 · 51.42 | 86.33 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 767.91 · 4.16 | 0.78 · 856.11 | 57.33 · 55.81 |
| s2_category | 384.43 · 4.29 | 0.51 · 11392.60 | 28.68 · 66.56 |
| s3_top_products | 766.46 · 4.67 | 0.87 · 509.61 | 56.46 · 24.83 |
| s4_segment_discount | 771.39 · 4.67 | 0.85 · 1378.98 | 57.34 · 57.85 |
| s5_high_value_customers | 385.70 · 5.31 | 0.55 · 1294.34 | 28.43 · 40.45 |
| s6_store_category_mix | 1541.97 · 5.57 | 1.88 · 274.43 | 115.74 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 574.79 | 1.03 | 70.22 | **8.19×** |
| mixed/8 | 737.24 | 1.52 | 94.24 | **7.82×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 97.41 · 10.11 | 0.22 · 973.94 | 11.87 · 18.18 |
| q2_category_rank | 47.26 · 0.84 | 0.08 · 5439.49 | 5.48 · 56.83 |
| q3_top_products | 93.78 · 2.27 | 0.18 · 235.00 | 11.92 · 14.97 |
| q4_segment_discount_rollup | 95.48 · 1.00 | 0.17 · 1282.34 | 11.75 · 43.52 |
| q5_high_value_customers | 47.48 · 1.84 | 0.05 · 385.59 | 6.00 · 7.49 |
| q6_store_category_mix | 192.59 · 3.29 | 0.36 · 119.81 | 23.38 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 123.15 · 56.83 | 0.23 · 4147.04 | 15.39 · 123.90 |
| q2_category_rank | 60.95 · 37.38 | 0.12 · 29097.98 | 7.74 · 169.98 |
| q3_top_products | 120.87 · 37.38 | 0.26 · 1064.96 | 16.10 · 109.57 |
| q4_segment_discount_rollup | 123.42 · 36.35 | 0.31 · 8742.14 | 15.37 · 290.81 |
| q5_high_value_customers | 60.19 · 31.49 | 0.12 · 1782.03 | 8.08 · 101.38 |
| q6_store_category_mix | 245.76 · 42.49 | 0.57 · 658.01 | 31.19 · 89.09 |



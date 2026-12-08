# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47993573496/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,208.66 | 6.23 | 356.69 | **9.00×** |
| mixed/8 | 7,484.68 | 9.94 | 520.46 | **14.38×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 538.55 · 0.24 | 1.13 · 111.28 | 58.86 · 10.11 |
| s2_category | 268.05 · 0.28 | 0.46 · 1261.57 | 30.04 · 17.15 |
| s3_top_products | 537.06 · 0.95 | 0.92 · 57.85 | 58.74 · 5.44 |
| s4_segment_discount | 534.77 · 0.43 | 1.00 · 117.76 | 59.33 · 9.86 |
| s5_high_value_customers | 267.26 · 1.29 | 0.53 · 140.48 | 29.63 · 8.32 |
| s6_store_category_mix | 1063.05 · 0.68 | 2.13 · 32.51 | 118.91 · 8.57 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1248.92 · 2.91 | 1.62 · 1064.96 | 85.84 · 40.45 |
| s2_category | 626.95 · 2.91 | 0.83 · 7004.88 | 43.15 · 50.69 |
| s3_top_products | 1245.49 · 3.23 | 1.81 · 339.97 | 85.74 · 19.71 |
| s4_segment_discount | 1248.73 · 3.17 | 1.67 · 1097.73 | 87.39 · 39.42 |
| s5_high_value_customers | 625.92 · 3.74 | 0.76 · 745.47 | 44.36 · 33.28 |
| s6_store_category_mix | 2505.22 · 3.68 | 3.32 · 161.79 | 170.70 · 33.28 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47993573496/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 421.43 | 0.85 | 48.20 | **8.74×** |
| mixed/8 | 528.46 | 1.10 | 64.83 | **8.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 69.57 · 9.60 | 0.13 · 1425.41 | 7.88 · 25.34 |
| q2_category_rank | 34.57 · 0.66 | 0.06 · 8309.27 | 3.98 · 84.99 |
| q3_top_products | 69.80 · 2.33 | 0.20 · 307.20 | 8.06 · 18.69 |
| q4_segment_discount_rollup | 72.17 · 0.89 | 0.10 · 1621.57 | 8.15 · 52.73 |
| q5_high_value_customers | 35.12 · 2.08 | 0.10 · 511.10 | 4.15 · 7.74 |
| q6_store_category_mix | 139.15 · 2.53 | 0.26 · 153.46 | 15.82 · 11.39 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 88.77 · 70.66 | 0.19 · 7243.96 | 11.36 · 174.08 |
| q2_category_rank | 44.05 · 39.42 | 0.07 · 43430.59 | 5.33 · 247.81 |
| q3_top_products | 85.34 · 42.49 | 0.17 · 1817.38 | 10.36 · 157.69 |
| q4_segment_discount_rollup | 87.60 · 44.54 | 0.21 · 13128.19 | 10.82 · 413.69 |
| q5_high_value_customers | 43.60 · 39.42 | 0.13 · 2437.84 | 5.33 · 133.12 |
| q6_store_category_mix | 176.72 · 46.59 | 0.33 · 778.24 | 21.35 · 123.90 |



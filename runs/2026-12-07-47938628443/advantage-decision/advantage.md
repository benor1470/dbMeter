# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47938628443/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,921.58 | 3.79 | 247.03 | **7.78×** |
| mixed/8 | 4,712.35 | 5.28 | 336.00 | **14.02×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 319.89 · 0.68 | 0.57 · 194.37 | 41.05 · 12.67 |
| s2_category | 159.65 · 0.82 | 0.30 · 1969.19 | 20.47 · 17.66 |
| s3_top_products | 319.98 · 2.08 | 0.57 · 97.28 | 40.22 · 5.70 |
| s4_segment_discount | 318.23 · 1.17 | 0.62 · 231.42 | 40.30 · 13.18 |
| s5_high_value_customers | 159.88 · 2.65 | 0.22 · 247.75 | 20.72 · 9.34 |
| s6_store_category_mix | 641.32 · 1.36 | 1.48 · 56.41 | 83.52 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 786.50 · 4.00 | 0.76 · 2171.84 | 55.48 · 57.85 |
| s2_category | 388.13 · 4.06 | 0.44 · 12970.99 | 28.10 · 68.61 |
| s3_top_products | 785.21 · 4.42 | 0.99 · 974.85 | 56.08 · 25.86 |
| s4_segment_discount | 784.56 · 4.42 | 0.92 · 1480.97 | 54.85 · 58.88 |
| s5_high_value_customers | 394.30 · 5.05 | 0.42 · 1622.02 | 28.43 · 42.49 |
| s6_store_category_mix | 1567.86 · 5.18 | 1.71 · 380.93 | 112.56 · 45.57 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47938628443/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 542.69 | 1.10 | 60.93 | **8.91×** |
| mixed/8 | 687.17 | 1.59 | 83.79 | **8.20×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 89.11 · 7.74 | 0.19 · 999.45 | 9.95 · 20.73 |
| q2_category_rank | 44.72 · 0.60 | 0.05 · 6488.06 | 5.03 · 80.89 |
| q3_top_products | 90.36 · 1.90 | 0.16 · 235.52 | 10.08 · 16.64 |
| q4_segment_discount_rollup | 88.38 · 0.82 | 0.20 · 1283.39 | 10.15 · 40.45 |
| q5_high_value_customers | 45.75 · 1.68 | 0.10 · 380.93 | 5.13 · 7.23 |
| q6_store_category_mix | 182.81 · 1.87 | 0.35 · 117.21 | 20.18 · 10.11 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.90 · 72.70 | 0.21 · 6062.68 | 14.09 · 137.22 |
| q2_category_rank | 57.33 · 49.66 | 0.12 · 30670.85 | 6.81 · 202.75 |
| q3_top_products | 114.53 · 49.66 | 0.26 · 1130.49 | 13.65 · 121.86 |
| q4_segment_discount_rollup | 112.71 · 49.66 | 0.25 · 8060.93 | 14.34 · 323.58 |
| q5_high_value_customers | 56.42 · 50.69 | 0.15 · 1916.93 | 7.11 · 109.57 |
| q6_store_category_mix | 229.81 · 53.76 | 0.49 · 755.87 | 27.99 · 97.28 |



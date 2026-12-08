# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47984221664/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,094.55 | 5.73 | 347.85 | **8.90×** |
| mixed/8 | 7,183.87 | 9.75 | 506.44 | **14.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 521.08 · 0.28 | 1.00 · 111.17 | 58.02 · 10.62 |
| s2_category | 260.05 · 0.39 | 0.47 · 1284.24 | 29.18 · 16.64 |
| s3_top_products | 510.04 · 1.01 | 1.03 · 58.88 | 59.21 · 4.29 |
| s4_segment_discount | 515.13 · 0.47 | 1.00 · 119.81 | 56.93 · 10.11 |
| s5_high_value_customers | 256.88 · 1.46 | 0.43 · 137.22 | 29.55 · 8.57 |
| s6_store_category_mix | 1031.78 · 0.76 | 1.75 · 34.30 | 116.47 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1194.02 · 3.42 | 1.53 · 892.93 | 85.22 · 41.47 |
| s2_category | 598.63 · 3.49 | 0.83 · 7142.46 | 41.83 · 52.73 |
| s3_top_products | 1200.75 · 3.74 | 1.62 · 356.35 | 85.09 · 19.20 |
| s4_segment_discount | 1200.36 · 3.68 | 1.47 · 1163.26 | 85.17 · 41.47 |
| s5_high_value_customers | 599.73 · 4.29 | 0.90 · 811.01 | 42.78 · 33.28 |
| s6_store_category_mix | 2397.26 · 4.29 | 3.50 · 178.18 | 169.51 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47984221664/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 383.75 | not scored | 38.43 | unqualified |
| mixed/8 | 503.05 | 0.87 | 48.06 | **10.47×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 65.26 · 10.37 | unscored | 6.32 · 31.49 |
| q2_category_rank | 30.62 · 0.85 | unscored | 3.37 · 84.99 |
| q3_top_products | 63.97 · 2.98 | unscored | 6.63 · 21.76 |
| q4_segment_discount_rollup | 65.08 · 1.17 | unscored | 6.42 · 84.99 |
| q5_high_value_customers | 32.02 · 2.46 | unscored | 3.28 · 7.36 |
| q6_store_category_mix | 125.85 · 2.78 | unscored | 12.93 · 11.65 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 82.86 · 95.23 | 0.11 · 6700.24 | 8.14 · 227.33 |
| q2_category_rank | 41.20 · 62.98 | 0.07 · 51904.51 | 4.02 · 331.77 |
| q3_top_products | 83.58 · 64.00 | 0.14 · 1687.55 | 7.94 · 206.85 |
| q4_segment_discount_rollup | 83.81 · 62.98 | 0.14 · 12976.13 | 8.19 · 565.25 |
| q5_high_value_customers | 42.14 · 62.98 | 0.08 · 2820.31 | 3.83 · 174.08 |
| q6_store_category_mix | 166.84 · 68.61 | 0.32 · 1085.48 | 15.73 · 157.69 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 2): No successful execution of declared scenario q5_high_value_customers
- mixed/1: missing valid postgres trials


# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48161506646/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,895.52 | 5.60 | 343.88 | **8.42×** |
| mixed/8 | 6,593.68 | 9.65 | 510.55 | **12.91×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 477.00 · 0.35 | 0.95 · 110.79 | 58.03 · 10.62 |
| s2_category | 242.92 · 0.43 | 0.48 · 1281.47 | 28.90 · 16.64 |
| s3_top_products | 483.19 · 1.07 | 1.03 · 60.47 | 58.02 · 5.57 |
| s4_segment_discount | 480.30 · 0.58 | 0.95 · 121.72 | 57.16 · 10.11 |
| s5_high_value_customers | 242.21 · 1.46 | 0.38 · 137.22 | 29.90 · 8.83 |
| s6_store_category_mix | 965.92 · 0.82 | 2.04 · 34.09 | 113.56 · 9.09 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1103.41 · 3.74 | 1.48 · 696.32 | 84.32 · 41.47 |
| s2_category | 550.90 · 3.74 | 0.86 · 7274.49 | 41.99 · 52.73 |
| s3_top_products | 1101.13 · 4.00 | 1.76 · 348.16 | 83.62 · 20.22 |
| s4_segment_discount | 1097.68 · 3.94 | 1.55 · 1228.80 | 86.30 · 40.45 |
| s5_high_value_customers | 555.53 · 4.42 | 0.91 · 942.08 | 42.29 · 33.28 |
| s6_store_category_mix | 2193.01 · 4.67 | 3.29 · 178.18 | 170.29 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48161506646/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 395.98 | not scored | 46.14 | unqualified |
| mixed/8 | 501.47 | 0.80 | 65.88 | **7.61×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 65.72 · 10.11 | unscored | 7.48 · 26.88 |
| q2_category_rank | 33.60 · 0.71 | unscored | 3.75 · 87.04 |
| q3_top_products | 66.59 · 2.46 | unscored | 7.75 · 20.73 |
| q4_segment_discount_rollup | 64.67 · 0.94 | unscored | 8.12 · 54.78 |
| q5_high_value_customers | 33.77 · 2.14 | unscored | 3.78 · 10.88 |
| q6_store_category_mix | 133.61 · 2.85 | unscored | 15.36 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 84.48 · 91.14 | 0.15 · 5832.10 | 10.88 · 174.08 |
| q2_category_rank | 42.11 · 62.98 | 0.11 · 41418.75 | 5.27 · 256.00 |
| q3_top_products | 85.18 · 64.00 | 0.10 · 1318.12 | 11.07 · 149.50 |
| q4_segment_discount_rollup | 83.37 · 62.98 | 0.10 · 11665.41 | 10.80 · 405.50 |
| q5_high_value_customers | 41.10 · 64.00 | 0.09 · 2195.45 | 5.95 · 141.31 |
| q6_store_category_mix | 167.11 · 68.61 | 0.21 · 647.17 | 22.14 · 121.86 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 3): No successful execution of declared scenario q5_high_value_customers
- mixed/1: missing valid postgres trials


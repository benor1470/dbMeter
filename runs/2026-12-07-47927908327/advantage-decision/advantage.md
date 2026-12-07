# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47927908327/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,053.33 | 4.58 | 168.72 | **18.10×** |
| mixed/8 | 7,051.62 | 5.26 | 487.85 | **14.45×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 498.67 · 0.24 | 0.76 · 115.00 | 30.28 · 17.97 |
| s2_category | 256.33 · 0.21 | 0.51 · 1267.62 | 9.98 · 30.27 |
| s3_top_products | 512.33 · 0.97 | 1.02 · 58.73 | 30.95 · 6.46 |
| s4_segment_discount | 511.67 · 0.54 | 0.51 · 121.38 | 25.96 · 17.15 |
| s5_high_value_customers | 263.00 · 1.65 | 0.76 · 144.69 | 16.31 · 5.65 |
| s6_store_category_mix | 1011.33 · 0.84 | 1.02 · 32.51 | 55.24 · 23.30 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1193.47 · 3.10 | 0.58 · 371.62 | 80.20 · 41.47 |
| s2_category | 600.73 · 3.17 | 0.58 · 3874.25 | 37.27 · 57.85 |
| s3_top_products | 1215.45 · 3.49 | 1.17 · 182.04 | 84.86 · 22.78 |
| s4_segment_discount | 1161.51 · 3.36 | 1.56 · 487.42 | 83.86 · 41.47 |
| s5_high_value_customers | 577.42 · 3.87 | 0.58 · 744.34 | 38.60 · 38.40 |
| s6_store_category_mix | 2303.03 · 3.94 | 0.78 · 101.38 | 163.06 · 36.35 |


## Live sales-full — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47927908327/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 471.39 | not scored | 28.82 | unqualified |
| mixed/8 | 610.48 | not scored | 52.20 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 73.85 · 8.83 | unscored | 8.19 · 36.24 |
| q2_category_rank | 34.60 · 0.73 | unscored | 1.64 · 80.89 |
| q3_top_products | 83.50 · 2.65 | unscored | 4.26 · 65.02 |
| q4_segment_discount_rollup | 87.82 · 0.98 | unscored | 5.90 · 98.74 |
| q5_high_value_customers | 39.92 · 2.00 | unscored | 1.97 · 18.18 |
| q6_store_category_mix | 151.70 · 2.91 | unscored | 6.88 · 14.46 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 102.52 · 74.75 | unscored | 8.86 · 160.17 |
| q2_category_rank | 45.45 · 46.59 | unscored | 3.61 · 258.10 |
| q3_top_products | 110.15 · 47.62 | unscored | 7.22 · 161.79 |
| q4_segment_discount_rollup | 99.20 · 40.45 | unscored | 10.83 · 479.23 |
| q5_high_value_customers | 49.10 · 51.71 | unscored | 5.25 · 125.94 |
| q6_store_category_mix | 204.05 · 41.47 | unscored | 16.41 · 113.66 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): Incomplete measured window
- ('postgres', 'mixed/8', 1): No successful execution of declared scenario q2_category_rank
- mixed/1: missing valid postgres trials
- mixed/8: missing valid postgres trials


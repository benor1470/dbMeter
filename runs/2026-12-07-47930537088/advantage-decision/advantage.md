# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47930537088/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,074.98 | 6.60 | 179.26 | **17.15×** |
| mixed/8 | 7,140.57 | not scored | 507.80 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 513.50 · 0.13 | 1.65 · 111.15 | 24.85 · 13.93 |
| s2_category | 265.58 · 0.26 | 0.33 · 1266.34 | 15.24 · 27.90 |
| s3_top_products | 517.83 · 1.07 | 0.99 · 59.46 | 27.17 · 7.10 |
| s4_segment_discount | 524.83 · 0.57 | 0.99 · 125.56 | 36.12 · 10.37 |
| s5_high_value_customers | 269.24 · 1.46 | 0.33 · 137.68 | 14.58 · 9.07 |
| s6_store_category_mix | 984.01 · 0.73 | 2.31 · 34.30 | 61.30 · 10.88 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1163.56 · 3.55 | unscored | 85.69 · 42.49 |
| s2_category | 594.27 · 3.17 | unscored | 38.19 · 51.71 |
| s3_top_products | 1198.20 · 3.49 | unscored | 91.00 · 23.30 |
| s4_segment_discount | 1220.85 · 3.81 | unscored | 83.03 · 41.47 |
| s5_high_value_customers | 589.61 · 3.94 | unscored | 39.19 · 29.44 |
| s6_store_category_mix | 2374.08 · 4.00 | unscored | 170.71 · 35.33 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/8', 1): No successful execution of declared scenario s3_top_products
- mixed/8: missing valid postgres trials

## Live sales-full — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47930537088/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 580.33 | not scored | 36.65 | unqualified |
| mixed/8 | 687.44 | not scored | 68.76 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 83.33 · 8.57 | unscored | 6.66 · 29.91 |
| q2_category_rank | 50.67 · 0.52 | unscored | 3.67 · 99.28 |
| q3_top_products | 97.67 · 1.77 | unscored | 6.00 · 54.61 |
| q4_segment_discount_rollup | 106.33 · 0.76 | unscored | 6.00 · 64.00 |
| q5_high_value_customers | 51.67 · 1.61 | unscored | 2.33 · 5.16 |
| q6_store_category_mix | 190.67 · 1.90 | unscored | 12.00 · 84.99 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.68 · 51.71 | unscored | 13.10 · 133.12 |
| q2_category_rank | 65.96 · 47.62 | unscored | 8.19 · 218.01 |
| q3_top_products | 110.37 · 29.44 | unscored | 11.46 · 169.98 |
| q4_segment_discount_rollup | 108.39 · 30.46 | unscored | 11.46 · 397.26 |
| q5_high_value_customers | 59.99 · 47.62 | unscored | 3.27 · 102.65 |
| q6_store_category_mix | 228.04 · 33.28 | unscored | 21.28 · 125.19 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): Incomplete measured window
- ('postgres', 'mixed/8', 1): No successful execution of declared scenario q1_region_month
- mixed/1: missing valid postgres trials
- mixed/8: missing valid postgres trials


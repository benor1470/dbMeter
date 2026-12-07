# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47929914882/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,780.00 | 4.42 | 160.32 | **17.34×** |
| mixed/8 | 6,870.09 | not scored | 457.88 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 455.00 · 0.36 | 0.49 · 111.61 | 27.49 · 19.71 |
| s2_category | 225.33 · 0.52 | 0.49 · 1327.10 | 14.91 · 33.28 |
| s3_top_products | 462.67 · 1.20 | 0.98 · 59.87 | 20.54 · 2.72 |
| s4_segment_discount | 470.00 · 0.54 | 1.23 · 123.50 | 28.82 · 14.97 |
| s5_high_value_customers | 239.00 · 1.58 | 0.25 · 138.14 | 13.91 · 9.09 |
| s6_store_category_mix | 928.00 · 1.00 | 0.98 · 33.15 | 54.65 · 12.16 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1143.57 · 2.85 | unscored | 74.59 · 45.57 |
| s2_category | 571.95 · 2.72 | unscored | 44.96 · 60.93 |
| s3_top_products | 1134.24 · 2.91 | unscored | 75.59 · 22.27 |
| s4_segment_discount | 1121.25 · 2.72 | unscored | 69.60 · 48.64 |
| s5_high_value_customers | 598.27 · 3.74 | unscored | 36.30 · 34.30 |
| s6_store_category_mix | 2300.80 · 3.36 | unscored | 156.84 · 38.40 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/8', 1): No successful execution of declared scenario s2_category
- mixed/8: missing valid postgres trials

## Live sales-full — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47929914882/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 363.64 | not scored | 15.18 | unqualified |
| mixed/8 | 515.66 | not scored | 39.82 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 57.28 · 10.62 | unscored | 1.98 · 190.46 |
| q2_category_rank | 31.64 · 0.89 | unscored | 0.99 · 121.86 |
| q3_top_products | 58.61 · 3.23 | unscored | 3.30 · 109.57 |
| q4_segment_discount_rollup | 61.61 · 1.58 | unscored | 3.30 · 128.00 |
| q5_high_value_customers | 30.30 · 3.49 | unscored | 0.99 · 356.35 |
| q6_store_category_mix | 124.21 · 3.23 | unscored | 4.62 · 184.92 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 76.82 · 68.61 | unscored | 5.83 · 265.83 |
| q2_category_rank | 50.45 · 34.26 | unscored | 2.91 · 338.24 |
| q3_top_products | 87.70 · 37.38 | unscored | 4.53 · 251.19 |
| q4_segment_discount_rollup | 88.69 · 37.38 | unscored | 4.86 · 581.63 |
| q5_high_value_customers | 42.86 · 36.35 | unscored | 3.88 · 174.08 |
| q6_store_category_mix | 169.14 · 41.47 | unscored | 17.81 · 794.62 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): No successful execution of declared scenario q1_region_month
- ('postgres', 'mixed/8', 1): No successful execution of declared scenario q1_region_month
- mixed/1: missing valid postgres trials
- mixed/8: missing valid postgres trials


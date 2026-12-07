# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47925811351/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,111.67 | not scored | 148.37 | unqualified |
| mixed/8 | 7,040.32 | 6.90 | 488.54 | **14.41×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 535.67 · 0.16 | unscored | 22.29 · 17.97 |
| s2_category | 265.33 · 0.41 | unscored | 11.98 · 29.42 |
| s3_top_products | 524.67 · 1.00 | unscored | 27.28 · 4.93 |
| s4_segment_discount | 503.67 · 0.55 | unscored | 23.29 · 19.71 |
| s5_high_value_customers | 256.00 · 1.39 | unscored | 14.64 · 7.30 |
| s6_store_category_mix | 1026.33 · 0.79 | unscored | 48.90 · 12.41 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1166.94 · 2.91 | 0.89 · 450.87 | 76.72 · 50.69 |
| s2_category | 588.80 · 3.10 | 0.44 · 3833.86 | 37.20 · 54.78 |
| s3_top_products | 1190.60 · 3.55 | 1.33 · 189.84 | 87.35 · 21.76 |
| s4_segment_discount | 1172.61 · 3.29 | 1.11 · 475.16 | 84.36 · 45.57 |
| s5_high_value_customers | 601.47 · 3.81 | 0.67 · 577.54 | 35.54 · 28.41 |
| s6_store_category_mix | 2319.89 · 3.87 | 2.45 · 133.10 | 167.39 · 36.35 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): No successful execution of declared scenario s1_region
- mixed/1: missing valid postgres trials

## Live sales-full — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47925811351/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 529.12 | not scored | 34.07 | unqualified |
| mixed/8 | 689.78 | not scored | 73.88 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 93.18 · 7.87 | unscored | 6.49 · 32.00 |
| q2_category_rank | 38.60 · 0.48 | unscored | 3.57 · 111.61 |
| q3_top_products | 90.85 · 1.68 | unscored | 4.22 · 55.81 |
| q4_segment_discount_rollup | 91.18 · 0.65 | unscored | 4.22 · 55.81 |
| q5_high_value_customers | 37.27 · 1.49 | unscored | 4.22 · 9.34 |
| q6_store_category_mix | 178.04 · 1.81 | unscored | 11.36 · 20.73 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.47 · 68.61 | unscored | 13.40 · 145.41 |
| q2_category_rank | 52.42 · 45.57 | unscored | 6.54 · 246.21 |
| q3_top_products | 111.81 · 46.59 | unscored | 10.79 · 143.55 |
| q4_segment_discount_rollup | 109.16 · 44.54 | unscored | 11.44 · 356.35 |
| q5_high_value_customers | 58.06 · 29.44 | unscored | 4.58 · 108.89 |
| q6_store_category_mix | 243.86 · 37.38 | unscored | 27.13 · 97.28 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): No successful execution of declared scenario q1_region_month
- ('postgres', 'mixed/8', 1): No successful execution of declared scenario q1_region_month
- mixed/1: missing valid postgres trials
- mixed/8: missing valid postgres trials


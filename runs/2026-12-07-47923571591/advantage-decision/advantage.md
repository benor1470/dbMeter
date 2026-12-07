# Advantage gate failed — do not merge or claim a win

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47923571591/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,929.67 | 4.40 | 156.33 | **18.74×** |
| mixed/8 | 7,020.32 | not scored | 465.25 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 483.67 · 0.42 | 0.55 · 111.61 | 31.00 · 14.21 |
| s2_category | 243.00 · 0.48 | 0.55 · 1284.40 | 10.33 · 34.30 |
| s3_top_products | 480.67 · 0.97 | 0.55 · 60.55 | 27.67 · 3.93 |
| s4_segment_discount | 475.33 · 0.63 | 0.82 · 123.90 | 30.00 · 14.35 |
| s5_high_value_customers | 254.00 · 1.61 | 0.27 · 138.47 | 13.67 · 8.72 |
| s6_store_category_mix | 993.00 · 0.85 | 1.65 · 34.30 | 43.67 · 12.67 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1175.88 · 3.10 | unscored | 72.50 · 45.57 |
| s2_category | 587.28 · 3.23 | unscored | 39.57 · 58.88 |
| s3_top_products | 1147.57 · 3.55 | unscored | 76.82 · 20.73 |
| s4_segment_discount | 1192.21 · 3.29 | unscored | 74.49 · 43.52 |
| s5_high_value_customers | 593.60 · 3.87 | unscored | 43.23 · 37.38 |
| s6_store_category_mix | 2323.78 · 4.06 | unscored | 158.63 · 38.40 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/8', 1): No successful execution of declared scenario s5_high_value_customers
- mixed/8: missing valid postgres trials

## Live sales-full — smoke

Evidence: https://github.com/benor1470/dbMeter/actions/runs/47923571591/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 465.40 | not scored | 35.15 | unqualified |
| mixed/8 | 623.47 | not scored | 57.64 | unqualified |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 79.17 · 8.83 | unscored | 5.31 · 35.33 |
| q2_category_rank | 38.59 · 0.81 | unscored | 2.98 · 86.62 |
| q3_top_products | 87.82 · 2.59 | unscored | 6.96 · 62.98 |
| q4_segment_discount_rollup | 68.53 · 0.98 | unscored | 3.98 · 95.23 |
| q5_high_value_customers | 43.25 · 2.08 | unscored | 3.32 · 8.21 |
| q6_store_category_mix | 148.04 · 2.40 | unscored | 12.60 · 103.42 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 103.47 · 70.66 | unscored | 8.47 · 185.97 |
| q2_category_rank | 52.23 · 34.30 | unscored | 6.19 · 219.13 |
| q3_top_products | 94.21 · 51.71 | unscored | 10.09 · 159.91 |
| q4_segment_discount_rollup | 103.47 · 32.51 | unscored | 8.79 · 443.13 |
| q5_high_value_customers | 58.51 · 52.73 | unscored | 5.54 · 141.31 |
| q6_store_category_mix | 211.57 · 52.73 | unscored | 18.56 · 160.32 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): No successful execution of declared scenario q1_region_month
- ('postgres', 'mixed/8', 1): No successful execution of declared scenario q1_region_month
- mixed/1: missing valid postgres trials
- mixed/8: missing valid postgres trials


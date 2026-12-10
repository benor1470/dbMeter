# Advantage gate failed — do not merge or claim a win

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,552.22 | 153.66 | 159.98 | **84.71×** |
| s100000_topn/8 | 37,445.05 | 368.38 | 428.70 | **87.35×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 136.94 | 422.93 | 2,263.40 | 0.06× |
| s100000_filter/8 | 134.08 | 943.77 | 4,295.15 | 0.03× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 84,301.42 | 33,500.42 | 1,005.37 | **2.52×** |
| s1000000_pk/8 | 315,363.92 | 184,139.40 | 1,494.63 | 1.71× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 82,142.21 | 34,140.95 | 2,360.38 | **2.41×** |
| s100000_pk/8 | 312,300.17 | 183,569.60 | 4,138.16 | 1.70× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,065.30 | 5.24 | 362.75 | **8.45×** |
| mixed/8 | 6,976.23 | 9.59 | 518.20 | **13.46×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 511.15 · 0.24 | 0.75 · 114.73 | 60.40 · 10.11 |
| s2_category | 256.28 · 0.41 | 0.53 · 1261.57 | 29.43 · 16.00 |
| s3_top_products | 510.92 · 1.01 | 0.79 · 58.65 | 59.92 · 5.44 |
| s4_segment_discount | 510.57 · 0.45 | 0.85 · 117.76 | 60.29 · 10.11 |
| s5_high_value_customers | 255.50 · 1.26 | 0.40 · 137.22 | 30.03 · 8.57 |
| s6_store_category_mix | 1020.45 · 0.74 | 1.97 · 33.16 | 120.17 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1166.59 · 2.85 | 1.55 · 1224.59 | 87.22 · 40.45 |
| s2_category | 583.38 · 2.72 | 0.84 · 7011.68 | 42.88 · 52.73 |
| s3_top_products | 1161.96 · 3.04 | 1.65 · 495.62 | 86.80 · 20.22 |
| s4_segment_discount | 1156.29 · 2.98 | 1.68 · 1163.26 | 86.05 · 39.42 |
| s5_high_value_customers | 578.81 · 3.49 | 0.73 · 837.67 | 43.75 · 32.51 |
| s6_store_category_mix | 2329.19 · 3.55 | 3.14 · 182.27 | 172.69 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 354.63 | not scored | 39.55 | unqualified |
| mixed/8 | 473.11 | 0.84 | 50.00 | **9.46×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 59.83 · 11.65 | unscored | 6.38 · 29.95 |
| q2_category_rank | 28.77 · 1.01 | unscored | 3.08 · 91.14 |
| q3_top_products | 59.77 · 3.42 | unscored | 6.78 · 22.27 |
| q4_segment_discount_rollup | 58.20 · 1.36 | unscored | 6.48 · 74.75 |
| q5_high_value_customers | 29.22 · 2.59 | unscored | 3.20 · 8.32 |
| q6_store_category_mix | 118.68 · 3.17 | unscored | 13.40 · 12.67 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 78.81 · 82.94 | 0.18 · 10320.66 | 8.37 · 219.13 |
| q2_category_rank | 38.99 · 52.73 | 0.07 · 49807.36 | 4.31 · 323.58 |
| q3_top_products | 78.55 · 46.59 | 0.11 · 2015.23 | 8.14 · 194.56 |
| q4_segment_discount_rollup | 79.10 · 48.64 | 0.15 · 12948.73 | 8.54 · 532.48 |
| q5_high_value_customers | 39.80 · 57.85 | 0.08 · 3178.49 | 3.89 · 157.69 |
| q6_store_category_mix | 157.04 · 58.88 | 0.33 · 1064.96 | 16.90 · 153.60 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 3): No successful execution of declared scenario q3_top_products
- mixed/1: missing valid postgres trials
- Original fetch-all correctness job did not pass: failure
- size-scaling: one full artifact or the complete disjoint size partitions are required

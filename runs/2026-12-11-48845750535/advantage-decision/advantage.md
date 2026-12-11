# Advantage gate failed — do not merge or claim a win

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 12,219.90 | 149.13 | 162.08 | **75.39×** |
| s100000_topn/8 | 34,272.90 | 368.81 | 426.24 | **80.41×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 107.11 | 418.33 | 2,268.83 | 0.05× |
| s100000_filter/8 | 107.94 | 920.51 | 4,173.50 | 0.03× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 94,999.18 | 17,856.42 | 704.64 | **5.32×** |
| s1000000_pk/8 | 443,798.23 | 61,466.62 | 1,017.77 | **7.22×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 162,002.13 | 18,537.82 | 1,579.93 | **8.74×** |
| s100000_pk/8 | 619,142.58 | 97,118.96 | 3,009.55 | **6.38×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 8.40 | 47.01 | 729.02 | 0.01× |
| s1000000_filter/8 | 8.26 | 61.22 | 1,031.60 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,144.18 | 17.61 | 13.45 | **64.96×** |
| s1000000_topn/8 | 2,684.08 | 20.16 | 36.20 | **74.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 393.55 | not scored | 38.43 | unqualified |
| mixed/8 | 516.98 | 0.82 | 48.52 | **10.66×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 65.90 · 10.37 | unscored | 6.58 · 32.00 |
| q2_category_rank | 32.47 · 0.87 | unscored | 3.17 · 84.82 |
| q3_top_products | 66.23 · 3.04 | unscored | 6.33 · 21.76 |
| q4_segment_discount_rollup | 65.23 · 1.17 | unscored | 6.50 · 82.94 |
| q5_high_value_customers | 33.43 · 2.40 | unscored | 3.28 · 7.36 |
| q6_store_category_mix | 129.38 · 2.72 | unscored | 12.10 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 85.34 · 95.23 | 0.13 · 10354.69 | 8.37 · 235.52 |
| q2_category_rank | 42.48 · 66.56 | 0.07 · 48338.86 | 3.88 · 323.58 |
| q3_top_products | 86.20 · 68.61 | 0.12 · 1910.13 | 7.96 · 206.85 |
| q4_segment_discount_rollup | 85.47 · 66.56 | 0.11 · 11918.53 | 8.15 · 581.63 |
| q5_high_value_customers | 42.85 · 66.56 | 0.06 · 2771.89 | 3.73 · 178.18 |
| q6_store_category_mix | 171.43 · 72.70 | 0.28 · 838.31 | 16.21 · 161.79 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 3): No successful execution of declared scenario q5_high_value_customers
- mixed/1: missing valid postgres trials
- sales-subset: one full artifact or the complete disjoint size partitions are required

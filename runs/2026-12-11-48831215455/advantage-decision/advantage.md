# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 1,854.50 | 37.16 | 581.00 | **3.19×** |
| s1000000_filter/8 | 3,011.52 | 47.14 | 813.37 | **3.70×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 32,241.78 | 17,573.17 | 1,389.81 | 1.83× |
| s100000_pk/8 | 115,004.97 | 62,897.12 | 2,954.43 | 1.83× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 9,631.75 | 323.81 | 2,067.43 | **4.66×** |
| s100000_filter/8 | 24,086.58 | 701.23 | 4,304.06 | **5.60×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 44,391.43 | 29,705.00 | 1,146.21 | 1.49× |
| s1000000_pk/8 | 176,995.45 | 135,404.55 | 1,766.24 | 1.31× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,781.27 | 26.69 | 13.76 | **66.74×** |
| s1000000_topn/8 | 4,362.54 | 31.20 | 35.94 | **121.38×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 7,424.18 | 97.86 | 144.51 | **51.37×** |
| s100000_topn/8 | 19,281.81 | 216.67 | 382.65 | **50.39×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,642.12 | 6.02 | 342.85 | **7.71×** |
| mixed/8 | 6,805.68 | 10.01 | 504.31 | **13.50×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 439.20 · 0.42 | 0.80 · 111.61 | 57.55 · 10.62 |
| s2_category | 217.77 · 0.51 | 0.45 · 1278.09 | 28.62 · 16.64 |
| s3_top_products | 439.87 · 1.17 | 1.04 · 59.78 | 57.91 · 5.57 |
| s4_segment_discount | 439.83 · 0.61 | 1.03 · 121.86 | 57.52 · 10.11 |
| s5_high_value_customers | 219.88 · 1.55 | 0.56 · 137.22 | 28.57 · 8.57 |
| s6_store_category_mix | 884.75 · 1.01 | 1.87 · 33.28 | 113.91 · 9.09 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1138.64 · 2.72 | 1.43 · 967.51 | 83.72 · 41.47 |
| s2_category | 566.16 · 2.78 | 0.76 · 7274.49 | 42.46 · 51.71 |
| s3_top_products | 1133.23 · 3.04 | 1.72 · 356.35 | 84.45 · 19.71 |
| s4_segment_discount | 1132.71 · 3.04 | 1.79 · 1130.49 | 84.38 · 40.45 |
| s5_high_value_customers | 565.54 · 3.55 | 0.88 · 860.09 | 42.44 · 32.51 |
| s6_store_category_mix | 2269.10 · 3.74 | 3.17 · 206.85 | 168.86 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48831215455/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 459.29 | not scored | 49.79 | unqualified |
| mixed/8 | 590.52 | 1.34 | 65.23 | **9.05×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 76.87 · 11.39 | unscored | 8.43 · 24.32 |
| q2_category_rank | 38.06 · 0.89 | unscored | 3.93 · 70.66 |
| q3_top_products | 76.85 · 2.59 | unscored | 8.51 · 18.18 |
| q4_segment_discount_rollup | 77.33 · 1.10 | unscored | 8.50 · 56.83 |
| q5_high_value_customers | 38.15 · 2.03 | unscored | 4.20 · 7.23 |
| q6_store_category_mix | 151.98 · 3.55 | unscored | 16.41 · 10.37 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 98.66 · 76.80 | 0.20 · 8270.33 | 10.91 · 169.98 |
| q2_category_rank | 48.40 · 47.62 | 0.10 · 38015.13 | 5.60 · 243.71 |
| q3_top_products | 99.53 · 51.71 | 0.22 · 3935.87 | 10.77 · 161.79 |
| q4_segment_discount_rollup | 97.71 · 51.71 | 0.22 · 12189.69 | 10.61 · 430.08 |
| q5_high_value_customers | 48.27 · 51.71 | 0.12 · 2457.60 | 5.36 · 133.12 |
| q6_store_category_mix | 197.18 · 57.85 | 0.49 · 835.87 | 21.98 · 121.86 |

Gaps and invalid/missing evidence:

- ('postgres', 'mixed/1', 1): No successful execution of declared scenario q5_high_value_customers
- ('postgres', 'mixed/1', 2): No successful execution of declared scenario q5_high_value_customers
- mixed/1: missing valid postgres trials


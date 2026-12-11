# Advantage gate failed — do not merge or claim a win

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,576.53 | 152.85 | 159.98 | **84.87×** |
| s100000_topn/8 | 37,808.07 | 366.90 | 428.70 | **88.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:35Z, key bae13d9fc801)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:09Z, key 0d0dd8eeae6a)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 12,950.08 | 329.52 | 2,263.40 | **5.72×** |
| s100000_filter/8 | 33,917.30 | 718.47 | 4,295.15 | **7.90×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:49Z, key f35c51d8e1ae)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:19Z, key f271af6ec3d8)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 26,477.47 | 33,279.70 | 1,005.37 | 0.80× |
| s1000000_pk/8 | 111,820.80 | 186,318.92 | 1,494.63 | 0.60× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:27Z, key 452ba2ab8cd1)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:14Z, key 64500b45b6ba)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 81,153.93 | 13,224.92 | 2,360.38 | **6.14×** |
| s100000_pk/8 | 311,366.10 | 59,388.68 | 4,138.16 | **5.24×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:43Z, key ed975760e808)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:17Z, key c14ce8762d44)


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 1,929.78 | 44.15 | 723.60 | **2.67×** |
| s1000000_filter/8 | 3,012.90 | 59.58 | 1,023.95 | **2.94×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:18:46Z, key 4d1954c20293)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:18:46Z, key e07dfc2ecd4d)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,153.50 | 23.59 | 14.54 | **48.90×** |
| s1000000_topn/8 | 2,680.88 | 27.76 | 38.49 | **69.65×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:42Z, key 1dfcc39f42a0)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1 (recorded 2026-12-10T23:40:20Z, key f946d66785ec)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,947.90 | 3.40 | 362.75 | **8.13×** |
| mixed/8 | 6,740.96 | 6.00 | 518.20 | **13.01×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1 (recorded 2026-12-11T01:10:58Z, key 916d82a47ffe)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:15Z, key 103ee23a7382)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 489.29 · 0.43 | 0.73 · 190.35 | 60.40 · 10.11 |
| s2_category | 246.23 · 0.37 | 0.33 · 1883.25 | 29.43 · 16.00 |
| s3_top_products | 492.71 · 1.14 | 0.57 · 94.79 | 59.92 · 5.44 |
| s4_segment_discount | 491.06 · 0.63 | 0.45 · 178.18 | 60.29 · 10.11 |
| s5_high_value_customers | 247.85 · 1.33 | 0.32 · 202.75 | 30.03 · 8.57 |
| s6_store_category_mix | 981.70 · 0.85 | 1.07 · 52.45 | 120.17 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1127.53 · 3.42 | 0.82 · 1915.98 | 87.22 · 40.45 |
| s2_category | 557.32 · 3.42 | 0.46 · 11927.55 | 42.88 · 52.73 |
| s3_top_products | 1124.06 · 3.74 | 0.98 · 909.31 | 86.80 · 20.22 |
| s4_segment_discount | 1119.63 · 3.68 | 0.99 · 1193.59 | 86.05 · 39.42 |
| s5_high_value_customers | 561.99 · 4.16 | 0.52 · 1251.66 | 43.75 · 32.51 |
| s6_store_category_mix | 2243.41 · 4.29 | 1.93 · 290.81 | 172.69 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48761381125/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 516.26 | 0.98 | 39.55 | **13.05×** |
| mixed/8 | 668.16 | 1.55 | 50.00 | **13.36×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/2 (recorded 2026-12-11T02:47:37Z, key bda13f877c9c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T20:02:52Z, key 01377585eaea)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 85.85 · 8.13 | 0.15 · 991.23 | 6.38 · 29.95 |
| q2_category_rank | 42.58 · 0.65 | 0.08 · 6488.06 | 3.08 · 91.14 |
| q3_top_products | 85.45 · 2.03 | 0.17 · 238.77 | 6.78 · 22.27 |
| q4_segment_discount_rollup | 85.95 · 0.90 | 0.13 · 1284.48 | 6.48 · 74.75 |
| q5_high_value_customers | 43.23 · 1.71 | 0.08 · 389.12 | 3.20 · 8.32 |
| q6_store_category_mix | 171.92 · 2.08 | 0.25 · 116.77 | 13.40 · 12.67 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 112.34 · 72.70 | 0.26 · 4030.46 | 8.37 · 219.13 |
| q2_category_rank | 55.33 · 48.64 | 0.13 · 30670.85 | 4.31 · 323.58 |
| q3_top_products | 110.29 · 49.66 | 0.25 · 1482.13 | 8.14 · 194.56 |
| q4_segment_discount_rollup | 111.83 · 48.64 | 0.19 · 8192.00 | 8.54 · 532.48 |
| q5_high_value_customers | 56.41 · 48.64 | 0.12 · 1687.55 | 3.89 · 157.69 |
| q6_store_category_mix | 221.62 · 52.73 | 0.61 · 663.55 | 16.90 · 153.60 |



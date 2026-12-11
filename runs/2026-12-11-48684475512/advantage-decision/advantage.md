# Advantage gate failed — do not merge or claim a win

## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,630.40 | 152.85 | 159.98 | **85.20×** |
| s100000_topn/8 | 38,034.67 | 366.90 | 428.70 | **88.72×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:09Z, key 0d0dd8eeae6a)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 106.20 | 329.52 | 2,263.40 | 0.05× |
| s100000_filter/8 | 106.54 | 718.47 | 4,295.15 | 0.02× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:19Z, key f271af6ec3d8)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 84,599.52 | 33,279.70 | 1,005.37 | **2.54×** |
| s1000000_pk/8 | 316,443.33 | 186,318.92 | 1,494.63 | 1.70× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:14Z, key 64500b45b6ba)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 26,366.73 | 13,224.92 | 2,360.38 | 1.99× |
| s100000_pk/8 | 109,907.72 | 59,388.68 | 4,138.16 | 1.85× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:17Z, key c14ce8762d44)


## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 10.85 | 44.15 | 723.60 | 0.02× |
| s1000000_filter/8 | 10.89 | 59.58 | 1,023.95 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,518.06 | 23.59 | 14.54 | **64.36×** |
| s1000000_topn/8 | 3,503.87 | 27.76 | 38.49 | **91.03×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1 (recorded 2026-12-10T23:40:20Z, key f946d66785ec)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,091.20 | 3.40 | 362.75 | **5.76×** |
| mixed/8 | 4,922.25 | 6.00 | 518.20 | **9.50×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:15Z, key 103ee23a7382)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 345.18 · 0.57 | 0.73 · 190.35 | 60.40 · 10.11 |
| s2_category | 173.13 · 0.68 | 0.33 · 1883.25 | 29.43 · 16.00 |
| s3_top_products | 347.69 · 1.71 | 0.57 · 94.79 | 59.92 · 5.44 |
| s4_segment_discount | 351.17 · 0.95 | 0.45 · 178.18 | 60.29 · 10.11 |
| s5_high_value_customers | 176.58 · 2.08 | 0.32 · 202.75 | 30.03 · 8.57 |
| s6_store_category_mix | 699.59 · 1.10 | 1.07 · 52.45 | 120.17 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 821.44 · 4.16 | 0.82 · 1915.98 | 87.22 · 40.45 |
| s2_category | 408.63 · 4.16 | 0.46 · 11927.55 | 42.88 · 52.73 |
| s3_top_products | 816.91 · 4.67 | 0.98 · 909.31 | 86.80 · 20.22 |
| s4_segment_discount | 817.56 · 4.67 | 0.99 · 1193.59 | 86.05 · 39.42 |
| s5_high_value_customers | 409.29 · 5.31 | 0.52 · 1251.66 | 43.75 · 32.51 |
| s6_store_category_mix | 1643.64 · 5.31 | 1.93 · 290.81 | 172.69 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48684475512/attempts/2

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 523.37 | 0.98 | 39.55 | **13.23×** |
| mixed/8 | 678.55 | 1.55 | 50.00 | **13.57×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T20:02:52Z, key 01377585eaea)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 87.85 · 7.87 | 0.15 · 991.23 | 6.38 · 29.95 |
| q2_category_rank | 43.06 · 0.65 | 0.08 · 6488.06 | 3.08 · 91.14 |
| q3_top_products | 87.81 · 1.97 | 0.17 · 238.77 | 6.78 · 22.27 |
| q4_segment_discount_rollup | 87.89 · 0.87 | 0.13 · 1284.48 | 6.48 · 74.75 |
| q5_high_value_customers | 43.85 · 1.71 | 0.08 · 389.12 | 3.20 · 8.32 |
| q6_store_category_mix | 175.05 · 1.97 | 0.25 · 116.77 | 13.40 · 12.67 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.01 · 55.81 | 0.26 · 4030.46 | 8.37 · 219.13 |
| q2_category_rank | 56.81 · 30.98 | 0.13 · 30670.85 | 4.31 · 323.58 |
| q3_top_products | 112.83 · 33.28 | 0.25 · 1482.13 | 8.14 · 194.56 |
| q4_segment_discount_rollup | 114.34 · 33.28 | 0.19 · 8192.00 | 8.54 · 532.48 |
| q5_high_value_customers | 55.51 · 32.00 | 0.12 · 1687.55 | 3.89 · 157.69 |
| q6_store_category_mix | 228.39 · 36.35 | 0.61 · 663.55 | 16.90 · 153.60 |

- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt
- Campaign is outside this CI run/attempt/checkout: run_attempt

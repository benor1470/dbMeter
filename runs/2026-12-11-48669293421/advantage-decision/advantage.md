# Advantage gate failed — do not merge or claim a win

## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 46,244.37 | 30,868.03 | 2,360.38 | 1.50× |
| s100000_pk/8 | 182,374.11 | 146,439.27 | 4,138.16 | 1.25× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:17Z, key c14ce8762d44)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 81,596.40 | 32,493.56 | 1,005.37 | **2.51×** |
| s1000000_pk/8 | 307,704.25 | 181,306.72 | 1,494.63 | 1.70× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:14Z, key 64500b45b6ba)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,901.45 | 29.16 | 14.54 | **65.20×** |
| s1000000_topn/8 | 4,691.83 | 34.45 | 38.49 | **121.89×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,049.85 | 6.07 | 362.75 | **8.41×** |
| mixed/8 | 6,910.14 | 9.99 | 518.20 | **13.33×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T19:59:15Z, key 103ee23a7382)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 509.41 · 0.28 | 1.08 · 113.48 | 60.40 · 10.11 |
| s2_category | 253.28 · 0.37 | 0.47 · 1278.09 | 29.43 · 16.00 |
| s3_top_products | 505.49 · 0.97 | 1.18 · 58.74 | 59.92 · 5.44 |
| s4_segment_discount | 509.75 · 0.54 | 0.88 · 119.81 | 60.29 · 10.11 |
| s5_high_value_customers | 254.02 · 1.33 | 0.50 · 141.31 | 30.03 · 8.57 |
| s6_store_category_mix | 1015.78 · 0.69 | 1.93 · 33.28 | 120.17 · 8.83 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1144.30 · 3.49 | 1.82 · 942.08 | 87.22 · 40.45 |
| s2_category | 575.71 · 3.49 | 0.78 · 7274.49 | 42.88 · 52.73 |
| s3_top_products | 1153.83 · 3.74 | 1.65 · 512.00 | 86.80 · 20.22 |
| s4_segment_discount | 1148.08 · 3.68 | 1.74 · 1097.73 | 86.05 · 39.42 |
| s5_high_value_customers | 576.35 · 4.29 | 0.85 · 827.39 | 43.75 · 32.51 |
| s6_store_category_mix | 2300.86 · 4.29 | 3.10 · 235.52 | 172.69 · 34.30 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/48669293421/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 443.80 | 0.64 | 39.55 | **11.22×** |
| mixed/8 | 607.57 | 1.13 | 50.00 | **12.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48628450978/attempts/1 (recorded 2026-12-10T20:02:52Z, key 01377585eaea)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 75.33 · 9.09 | 0.14 · 1294.31 | 6.38 · 29.95 |
| q2_category_rank | 37.50 · 0.82 | 0.06 · 7274.49 | 3.08 · 91.14 |
| q3_top_products | 74.62 · 2.65 | 0.09 · 315.39 | 6.78 · 22.27 |
| q4_segment_discount_rollup | 73.67 · 1.07 | 0.14 · 1851.39 | 6.48 · 74.75 |
| q5_high_value_customers | 36.67 · 2.08 | 0.02 · 444.56 | 3.20 · 8.32 |
| q6_store_category_mix | 146.47 · 2.78 | 0.20 · 144.68 | 13.40 · 12.67 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 100.29 · 78.85 | 0.22 · 5791.03 | 8.37 · 219.13 |
| q2_category_rank | 49.51 · 52.73 | 0.09 · 37932.98 | 4.31 · 323.58 |
| q3_top_products | 102.29 · 55.81 | 0.19 · 1519.11 | 8.14 · 194.56 |
| q4_segment_discount_rollup | 100.96 · 54.78 | 0.20 · 10092.54 | 8.54 · 532.48 |
| q5_high_value_customers | 50.45 · 53.76 | 0.17 · 2317.21 | 3.89 · 157.69 |
| q6_store_category_mix | 202.87 · 58.88 | 0.42 · 870.91 | 16.90 · 153.60 |

- Original fetch-all correctness job did not pass: failure
- size-scaling: one full artifact or the complete disjoint size partitions are required

# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 8.56 | 47.01 | 729.02 | 0.01× |
| s1000000_filter/8 | 8.39 | 61.22 | 1,031.60 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6c7dfee39a6)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key 430823ce302d)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 235,048.25 | 18,537.82 | 1,579.93 | **12.68×** |
| s100000_pk/8 | 880,151.16 | 97,118.96 | 3,009.55 | **9.06×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6d8d4c60e8d)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key de3309d865af)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 106.99 | 418.33 | 2,268.83 | 0.05× |
| s100000_filter/8 | 106.73 | 920.51 | 4,173.50 | 0.03× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key dc0f0fac9825)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key 00b73694c1fe)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 176,120.93 | 17,856.42 | 704.64 | **9.86×** |
| s1000000_pk/8 | 633,651.10 | 61,466.62 | 1,017.77 | **10.31×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 408483864a03)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 9e68b42897e8)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,512.36 | 17.61 | 13.45 | **85.86×** |
| s1000000_topn/8 | 3,675.65 | 20.16 | 36.20 | **101.54×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key 191b2fb3628f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key c14d976af60a)


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 7,125.02 | 149.13 | 162.08 | **43.96×** |
| s100000_topn/8 | 19,387.63 | 368.81 | 426.24 | **45.49×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 52bfdd1e0baa)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 31982c18beae)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,968.98 | 3.53 | 265.29 | **11.19×** |
| mixed/8 | 6,795.32 | 5.79 | 353.76 | **19.21×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key 6258f859ee57)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key fa741e218aa8)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 497.08 · 0.32 | 0.46 · 197.50 | 44.26 · 12.16 |
| s2_category | 247.97 · 0.38 | 0.32 · 1884.16 | 21.97 · 16.64 |
| s3_top_products | 495.22 · 0.98 | 0.67 · 98.50 | 44.86 · 5.05 |
| s4_segment_discount | 491.42 · 0.48 | 0.61 · 194.00 | 44.33 · 12.16 |
| s5_high_value_customers | 249.45 · 1.33 | 0.25 · 218.22 | 22.30 · 8.83 |
| s6_store_category_mix | 989.08 · 0.73 | 1.17 · 54.62 | 88.28 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1140.18 · 2.85 | 0.99 · 2013.26 | 58.84 · 55.81 |
| s2_category | 568.20 · 2.85 | 0.52 · 10616.83 | 29.46 · 66.56 |
| s3_top_products | 1124.63 · 3.04 | 0.89 · 827.39 | 59.33 · 24.32 |
| s4_segment_discount | 1131.55 · 3.04 | 1.10 · 1359.87 | 58.36 · 55.81 |
| s5_high_value_customers | 562.38 · 3.55 | 0.55 · 1312.09 | 29.50 · 41.47 |
| s6_store_category_mix | 2268.39 · 3.74 | 1.85 · 348.16 | 117.35 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50010901060/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 472.23 | 0.66 | 38.43 | **12.29×** |
| mixed/8 | 628.21 | 0.89 | 48.52 | **12.95×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:23:34Z, key 2f11364e71a3)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:52:29Z, key af65be7b2a5d)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 77.84 · 8.32 | 0.07 · 1322.51 | 6.58 · 32.00 |
| q2_category_rank | 39.37 · 0.79 | 0.08 · 7405.57 | 3.17 · 84.82 |
| q3_top_products | 79.91 · 2.65 | 0.12 · 331.77 | 6.33 · 21.76 |
| q4_segment_discount_rollup | 79.85 · 1.01 | 0.11 · 2180.25 | 6.50 · 82.94 |
| q5_high_value_customers | 39.92 · 2.03 | 0.06 · 493.68 | 3.28 · 7.36 |
| q6_store_category_mix | 156.52 · 2.53 | 0.21 · 149.50 | 12.10 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 104.42 · 60.93 | 0.20 · 6174.09 | 8.37 · 235.52 |
| q2_category_rank | 53.27 · 32.51 | 0.11 · 38273.02 | 3.88 · 323.58 |
| q3_top_products | 104.47 · 35.33 | 0.16 · 1425.41 | 7.96 · 206.85 |
| q4_segment_discount_rollup | 103.15 · 34.30 | 0.13 · 11651.81 | 8.15 · 581.63 |
| q5_high_value_customers | 51.95 · 35.33 | 0.07 · 2763.97 | 3.73 · 178.18 |
| q6_store_category_mix | 207.46 · 39.42 | 0.33 · 970.43 | 16.21 · 161.79 |



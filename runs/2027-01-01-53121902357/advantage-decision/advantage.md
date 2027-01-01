# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 8.38 | 47.01 | 729.02 | 0.01× |
| s1000000_filter/8 | 8.26 | 61.22 | 1,031.60 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6c7dfee39a6)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key 430823ce302d)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 239,762.97 | 18,537.82 | 1,579.93 | **12.93×** |
| s100000_pk/8 | 908,160.10 | 97,118.96 | 3,009.55 | **9.35×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6d8d4c60e8d)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key de3309d865af)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 67.88 | 418.33 | 2,268.83 | 0.03× |
| s100000_filter/8 | 67.95 | 920.51 | 4,173.50 | 0.02× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key dc0f0fac9825)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key 00b73694c1fe)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 156,204.52 | 17,856.42 | 704.64 | **8.75×** |
| s1000000_pk/8 | 606,462.82 | 61,466.62 | 1,017.77 | **9.87×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 408483864a03)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 9e68b42897e8)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,923.80 | 17.61 | 13.45 | **109.22×** |
| s1000000_topn/8 | 4,721.29 | 20.16 | 36.20 | **130.43×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key 191b2fb3628f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key c14d976af60a)


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 13,380.17 | 149.13 | 162.08 | **82.55×** |
| s100000_topn/8 | 35,936.35 | 368.81 | 426.24 | **84.31×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 52bfdd1e0baa)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 31982c18beae)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,920.42 | 3.53 | 265.29 | **11.01×** |
| mixed/8 | 6,648.67 | 5.79 | 353.76 | **18.79×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key 6258f859ee57)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key fa741e218aa8)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 481.43 · 0.32 | 0.46 · 197.50 | 44.26 · 12.16 |
| s2_category | 244.70 · 0.41 | 0.32 · 1884.16 | 21.97 · 16.64 |
| s3_top_products | 485.20 · 1.00 | 0.67 · 98.50 | 44.86 · 5.05 |
| s4_segment_discount | 484.52 · 0.50 | 0.61 · 194.00 | 44.33 · 12.16 |
| s5_high_value_customers | 242.03 · 1.39 | 0.25 · 218.22 | 22.30 · 8.83 |
| s6_store_category_mix | 976.72 · 0.76 | 1.17 · 54.62 | 88.28 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1107.00 · 3.17 | 0.99 · 2013.26 | 58.84 · 55.81 |
| s2_category | 553.29 · 3.23 | 0.52 · 10616.83 | 29.46 · 66.56 |
| s3_top_products | 1110.61 · 3.42 | 0.89 · 827.39 | 59.33 · 24.32 |
| s4_segment_discount | 1111.96 · 3.42 | 1.10 · 1359.87 | 58.36 · 55.81 |
| s5_high_value_customers | 553.71 · 3.94 | 0.55 · 1312.09 | 29.50 · 41.47 |
| s6_store_category_mix | 2224.67 · 4.06 | 1.85 · 348.16 | 117.35 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/53121902357/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 416.54 | 0.66 | 38.43 | **10.84×** |
| mixed/8 | 540.99 | 0.89 | 48.52 | **11.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:23:34Z, key 2f11364e71a3)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:52:29Z, key af65be7b2a5d)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 67.60 · 9.86 | 0.07 · 1322.51 | 6.58 · 32.00 |
| q2_category_rank | 34.55 · 0.94 | 0.08 · 7405.57 | 3.17 · 84.82 |
| q3_top_products | 70.22 · 3.04 | 0.12 · 331.77 | 6.33 · 21.76 |
| q4_segment_discount_rollup | 70.37 · 1.17 | 0.11 · 2180.25 | 6.50 · 82.94 |
| q5_high_value_customers | 34.38 · 2.33 | 0.06 · 493.68 | 3.28 · 7.36 |
| q6_store_category_mix | 139.43 · 2.98 | 0.21 · 149.50 | 12.10 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 90.93 · 78.85 | 0.20 · 6174.09 | 8.37 · 235.52 |
| q2_category_rank | 46.05 · 53.76 | 0.11 · 38273.02 | 3.88 · 323.58 |
| q3_top_products | 91.08 · 50.69 | 0.16 · 1425.41 | 7.96 · 206.85 |
| q4_segment_discount_rollup | 89.65 · 53.76 | 0.13 · 11651.81 | 8.15 · 581.63 |
| q5_high_value_customers | 45.04 · 52.73 | 0.07 · 2763.97 | 3.73 · 178.18 |
| q6_store_category_mix | 180.61 · 56.83 | 0.33 · 970.43 | 16.21 · 161.79 |



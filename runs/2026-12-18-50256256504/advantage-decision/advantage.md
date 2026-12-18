# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 8.50 | 47.01 | 729.02 | 0.01× |
| s1000000_filter/8 | 8.31 | 61.22 | 1,031.60 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6c7dfee39a6)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key 430823ce302d)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 239,445.43 | 18,537.82 | 1,579.93 | **12.92×** |
| s100000_pk/8 | 905,209.62 | 97,118.96 | 3,009.55 | **9.32×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6d8d4c60e8d)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key de3309d865af)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 118,048.45 | 17,856.42 | 704.64 | **6.61×** |
| s1000000_pk/8 | 564,411.12 | 61,466.62 | 1,017.77 | **9.18×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 408483864a03)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 9e68b42897e8)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,179.30 | 17.61 | 13.45 | **66.95×** |
| s1000000_topn/8 | 2,837.66 | 20.16 | 36.20 | **78.39×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key 191b2fb3628f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key c14d976af60a)


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 9,331.40 | 149.13 | 162.08 | **57.57×** |
| s100000_topn/8 | 26,723.07 | 368.81 | 426.24 | **62.70×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 52bfdd1e0baa)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 31982c18beae)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,871.87 | 3.53 | 265.29 | **7.06×** |
| mixed/8 | 4,561.55 | 5.79 | 353.76 | **12.89×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key 6258f859ee57)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key fa741e218aa8)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 310.93 · 0.73 | 0.46 · 197.50 | 44.26 · 12.16 |
| s2_category | 154.30 · 0.85 | 0.32 · 1884.16 | 21.97 · 16.64 |
| s3_top_products | 312.80 · 2.08 | 0.67 · 98.50 | 44.86 · 5.05 |
| s4_segment_discount | 312.71 · 1.10 | 0.61 · 194.00 | 44.33 · 12.16 |
| s5_high_value_customers | 155.45 · 2.33 | 0.25 · 218.22 | 22.30 · 8.83 |
| s6_store_category_mix | 625.08 · 1.39 | 1.17 · 54.62 | 88.28 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 763.70 · 4.67 | 0.99 · 2013.26 | 58.84 · 55.81 |
| s2_category | 379.65 · 4.67 | 0.52 · 10616.83 | 29.46 · 66.56 |
| s3_top_products | 762.67 · 5.05 | 0.89 · 827.39 | 59.33 · 24.32 |
| s4_segment_discount | 760.34 · 5.05 | 1.10 · 1359.87 | 58.36 · 55.81 |
| s5_high_value_customers | 382.67 · 5.70 | 0.55 · 1312.09 | 29.50 · 41.47 |
| s6_store_category_mix | 1524.72 · 6.08 | 1.85 · 348.16 | 117.35 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/50256256504/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 342.83 | 0.66 | 38.43 | **8.92×** |
| mixed/8 | 434.76 | 0.89 | 48.52 | **8.96×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:23:34Z, key 2f11364e71a3)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:52:29Z, key af65be7b2a5d)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 56.48 · 11.65 | 0.07 · 1322.51 | 6.58 · 32.00 |
| q2_category_rank | 28.95 · 0.71 | 0.08 · 7405.57 | 3.17 · 84.82 |
| q3_top_products | 57.33 · 2.59 | 0.12 · 331.77 | 6.33 · 21.76 |
| q4_segment_discount_rollup | 57.00 · 0.97 | 0.11 · 2180.25 | 6.50 · 82.94 |
| q5_high_value_customers | 27.97 · 2.14 | 0.06 · 493.68 | 3.28 · 7.36 |
| q6_store_category_mix | 115.78 · 3.04 | 0.21 · 149.50 | 12.10 · 11.90 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 72.91 · 103.42 | 0.20 · 6174.09 | 8.37 · 235.52 |
| q2_category_rank | 35.53 · 68.61 | 0.11 · 38273.02 | 3.88 · 323.58 |
| q3_top_products | 72.72 · 72.70 | 0.16 · 1425.41 | 7.96 · 206.85 |
| q4_segment_discount_rollup | 71.46 · 68.61 | 0.13 · 11651.81 | 8.15 · 581.63 |
| q5_high_value_customers | 35.78 · 70.66 | 0.07 · 2763.97 | 3.73 · 178.18 |
| q6_store_category_mix | 146.06 · 76.80 | 0.33 · 970.43 | 16.21 · 161.79 |

- size-scaling: one full artifact or the complete disjoint size partitions are required

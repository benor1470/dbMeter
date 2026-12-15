# Advantage gate failed — do not merge or claim a win

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 8.39 | 47.01 | 729.02 | 0.01× |
| s1000000_filter/8 | 8.24 | 61.22 | 1,031.60 | 0.01× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6c7dfee39a6)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key 430823ce302d)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 231,035.38 | 18,537.82 | 1,579.93 | **12.46×** |
| s100000_pk/8 | 892,584.91 | 97,118.96 | 3,009.55 | **9.19×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key f6d8d4c60e8d)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:57Z, key de3309d865af)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 82.66 | 418.33 | 2,268.83 | 0.04× |
| s100000_filter/8 | 82.91 | 920.51 | 4,173.50 | 0.02× |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key dc0f0fac9825)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:56Z, key 00b73694c1fe)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,379.13 | 17.61 | 13.45 | **78.30×** |
| s1000000_topn/8 | 3,020.15 | 20.16 | 36.20 | **83.43×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key 191b2fb3628f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:48:51Z, key c14d976af60a)


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 12,394.28 | 149.13 | 162.08 | **76.47×** |
| s100000_topn/8 | 34,856.85 | 368.81 | 426.24 | **81.78×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 52bfdd1e0baa)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48845750535/attempts/1 (recorded 2026-12-11T18:49:00Z, key 31982c18beae)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49655229104/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 3,436.77 | 3.53 | 265.29 | **12.95×** |
| mixed/8 | 7,658.80 | 5.79 | 353.76 | **21.65×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key 6258f859ee57)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/49000744520/attempts/1 (recorded 2026-12-12T17:28:52Z, key fa741e218aa8)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 574.88 · 0.35 | 0.46 · 197.50 | 44.26 · 12.16 |
| s2_category | 283.82 · 0.34 | 0.32 · 1884.16 | 21.97 · 16.64 |
| s3_top_products | 571.27 · 1.04 | 0.67 · 98.50 | 44.86 · 5.05 |
| s4_segment_discount | 576.15 · 0.65 | 0.61 · 194.00 | 44.33 · 12.16 |
| s5_high_value_customers | 283.95 · 1.52 | 0.25 · 218.22 | 22.30 · 8.83 |
| s6_store_category_mix | 1146.70 · 0.90 | 1.17 · 54.62 | 88.28 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1277.47 · 3.04 | 0.99 · 2013.26 | 58.84 · 55.81 |
| s2_category | 635.63 · 3.10 | 0.52 · 10616.83 | 29.46 · 66.56 |
| s3_top_products | 1275.27 · 3.29 | 0.89 · 827.39 | 59.33 · 24.32 |
| s4_segment_discount | 1272.24 · 3.29 | 1.10 · 1359.87 | 58.36 · 55.81 |
| s5_high_value_customers | 638.72 · 3.68 | 0.55 · 1312.09 | 29.50 · 41.47 |
| s6_store_category_mix | 2552.72 · 3.94 | 1.85 · 348.16 | 117.35 · 44.54 |

- size-scaling: one full artifact or the complete disjoint size partitions are required
- sales-full: one full artifact or the complete disjoint size partitions are required

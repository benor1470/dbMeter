# Proven significant RAMSQL advantage

## Live size-scaling-1000000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_filter/1 | 2,371.22 | 61.13 | 505.55 | **4.69×** |
| s1000000_filter/8 | 3,961.75 | 81.00 | 679.00 | **5.83×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:15Z, key f26b311ebff7)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:15Z, key 7f696463cdf9)


## Live size-scaling-100000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_pk/1 | 113,281.08 | 23,033.70 | 1,917.77 | **4.92×** |
| s100000_pk/8 | 473,401.82 | 81,815.60 | 3,824.49 | **5.79×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:23Z, key 62f62af976f2)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:23Z, key a680fc4b1968)


## Live size-scaling-100000-filter — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_filter/1 | 6,826.27 | 334.93 | 1,842.34 | **3.71×** |
| s100000_filter/8 | 17,125.05 | 728.51 | 3,692.24 | **4.64×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:28Z, key a0e3d6c7175b)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:28Z, key a71e0f1b36f2)


## Live size-scaling-1000000-pk — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_pk/1 | 236,675.82 | 20,027.58 | 781.48 | **11.82×** |
| s1000000_pk/8 | 858,837.47 | 122,162.33 | 1,156.65 | **7.03×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:35Z, key b07e74d6a9a4)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:35Z, key 887d4ff40c55)


## Live size-scaling-1000000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s1000000_topn/1 | 1,143.27 | 29.95 | 14.84 | **38.17×** |
| s1000000_topn/8 | 2,511.22 | 34.81 | 38.77 | **64.77×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:17Z, key 833e83008a5c)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:17Z, key b71c6ea62a35)


## Live size-scaling-100000-topn — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| s100000_topn/1 | 14,362.73 | 201.14 | 198.68 | **71.41×** |
| s100000_topn/8 | 35,853.55 | 445.23 | 531.71 | **67.43×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:11Z, key 10934b798602)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:11Z, key d884ad117589)


## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,044.88 | 3.40 | 259.08 | **7.89×** |
| mixed/8 | 4,938.07 | 5.67 | 344.11 | **14.35×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:44Z, key 6bc398f71c41)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:44Z, key 97d3178ba6b7)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 340.12 · 0.24 | 0.57 · 194.56 | 43.88 · 12.16 |
| s2_category | 168.33 · 0.61 | 0.33 · 1884.16 | 21.28 · 18.69 |
| s3_top_products | 342.07 · 1.46 | 0.73 · 95.23 | 44.07 · 4.29 |
| s4_segment_discount | 339.85 · 0.92 | 0.48 · 201.50 | 43.28 · 12.93 |
| s5_high_value_customers | 170.12 · 1.94 | 0.27 · 210.94 | 21.27 · 8.57 |
| s6_store_category_mix | 685.73 · 1.26 | 1.03 · 51.42 | 86.33 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 822.54 · 3.42 | 0.78 · 856.11 | 57.33 · 55.81 |
| s2_category | 411.40 · 3.49 | 0.51 · 11392.60 | 28.68 · 66.56 |
| s3_top_products | 824.79 · 3.87 | 0.87 · 509.61 | 56.46 · 24.83 |
| s4_segment_discount | 821.81 · 3.87 | 0.85 · 1378.98 | 57.34 · 57.85 |
| s5_high_value_customers | 410.05 · 4.54 | 0.55 · 1294.34 | 28.43 · 40.45 |
| s6_store_category_mix | 1647.48 · 4.67 | 1.88 · 274.43 | 115.74 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52402989849/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 456.89 | 1.03 | 70.22 | **6.51×** |
| mixed/8 | 579.84 | 1.52 | 94.24 | **6.15×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:36:24Z, key a623774ecc9f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:36:24Z, key a293de9bc638)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 74.13 · 10.88 | 0.22 · 973.94 | 11.87 · 18.18 |
| q2_category_rank | 39.12 · 0.85 | 0.08 · 5439.49 | 5.48 · 56.83 |
| q3_top_products | 75.66 · 2.65 | 0.18 · 235.00 | 11.92 · 14.97 |
| q4_segment_discount_rollup | 74.86 · 1.10 | 0.17 · 1282.34 | 11.75 · 43.52 |
| q5_high_value_customers | 38.20 · 2.08 | 0.05 · 385.59 | 6.00 · 7.49 |
| q6_store_category_mix | 153.10 · 3.55 | 0.36 · 119.81 | 23.38 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 96.80 · 66.56 | 0.23 · 4147.04 | 15.39 · 123.90 |
| q2_category_rank | 46.64 · 35.33 | 0.12 · 29097.98 | 7.74 · 169.98 |
| q3_top_products | 96.18 · 46.59 | 0.26 · 1064.96 | 16.10 · 109.57 |
| q4_segment_discount_rollup | 96.98 · 38.40 | 0.31 · 8742.14 | 15.37 · 290.81 |
| q5_high_value_customers | 48.75 · 37.38 | 0.12 · 1782.03 | 8.08 · 101.38 |
| q6_store_category_mix | 193.30 · 44.54 | 0.57 · 658.01 | 31.19 · 89.09 |



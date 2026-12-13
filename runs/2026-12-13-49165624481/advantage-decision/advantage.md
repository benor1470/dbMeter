# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49165624481/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 1,762.55 | 5.29 | 327.50 | **5.38×** |
| mixed/8 | 4,513.75 | 9.02 | 481.99 | **9.36×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1 (recorded 2026-12-11T22:27:07Z, key 6bc398f71c41)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1 (recorded 2026-12-11T22:27:07Z, key 97d3178ba6b7)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 294.00 · 0.23 | 0.85 · 123.90 | 54.61 · 10.62 |
| s2_category | 147.78 · 0.35 | 0.43 · 1359.87 | 27.30 · 17.66 |
| s3_top_products | 290.95 · 1.58 | 0.93 · 64.82 | 55.38 · 5.44 |
| s4_segment_discount | 292.40 · 0.79 | 0.90 · 131.82 | 55.66 · 10.62 |
| s5_high_value_customers | 147.96 · 2.08 | 0.48 · 145.41 | 27.18 · 8.83 |
| s6_store_category_mix | 590.62 · 1.55 | 1.73 · 36.35 | 107.53 · 9.09 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 755.79 · 3.55 | 1.54 · 1254.28 | 81.02 · 42.49 |
| s2_category | 375.84 · 3.62 | 0.74 · 7929.85 | 40.78 · 53.76 |
| s3_top_products | 757.89 · 4.06 | 1.44 · 614.40 | 80.72 · 21.25 |
| s4_segment_discount | 749.99 · 4.00 | 1.58 · 1390.22 | 79.53 · 41.47 |
| s5_high_value_customers | 372.94 · 4.67 | 0.65 · 860.16 | 39.68 · 33.28 |
| s6_store_category_mix | 1493.20 · 5.05 | 2.98 · 251.90 | 161.53 · 36.35 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/49165624481/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 545.19 | 0.59 | 41.56 | **13.12×** |
| mixed/8 | 685.83 | 0.90 | 55.05 | **12.46×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1 (recorded 2026-12-11T22:30:08Z, key a623774ecc9f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/48883753510/attempts/1 (recorded 2026-12-11T22:30:08Z, key a293de9bc638)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 90.65 · 9.34 | 0.11 · 1718.87 | 6.81 · 33.28 |
| q2_category_rank | 45.25 · 0.25 | 0.05 · 8654.35 | 3.75 · 84.99 |
| q3_top_products | 91.33 · 1.84 | 0.08 · 397.31 | 6.58 · 22.78 |
| q4_segment_discount_rollup | 90.53 · 0.76 | 0.11 · 2195.45 | 7.03 · 61.95 |
| q5_high_value_customers | 46.25 · 1.42 | 0.05 · 628.72 | 3.63 · 7.74 |
| q6_store_category_mix | 180.90 · 2.72 | 0.20 · 181.65 | 13.91 · 11.39 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 114.24 · 68.61 | 0.15 · 7667.71 | 9.09 · 210.94 |
| q2_category_rank | 56.44 · 33.28 | 0.07 · 54001.66 | 4.86 · 290.81 |
| q3_top_products | 113.40 · 36.35 | 0.17 · 1785.86 | 9.06 · 182.27 |
| q4_segment_discount_rollup | 114.00 · 40.45 | 0.15 · 15053.50 | 9.62 · 479.23 |
| q5_high_value_customers | 55.84 · 34.30 | 0.09 · 3112.96 | 4.75 · 153.60 |
| q6_store_category_mix | 227.69 · 43.52 | 0.28 · 1091.60 | 17.62 · 133.12 |



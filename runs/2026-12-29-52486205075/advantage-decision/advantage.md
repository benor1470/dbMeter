# Proven significant RAMSQL advantage

Size scaling is not part of this run: it runs once a day (scheduled run of this workflow).

## Live sales-subset — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52486205075/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 2,662.90 | 3.40 | 259.08 | **10.28×** |
| mixed/8 | 6,743.75 | 5.67 | 344.11 | **19.60×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:44Z, key 6bc398f71c41)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:34:44Z, key 97d3178ba6b7)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 443.98 · 0.28 | 0.57 · 194.56 | 43.88 · 12.16 |
| s2_category | 223.02 · 0.28 | 0.33 · 1884.16 | 21.28 · 18.69 |
| s3_top_products | 443.73 · 1.00 | 0.73 · 95.23 | 44.07 · 4.29 |
| s4_segment_discount | 445.27 · 0.51 | 0.48 · 201.50 | 43.28 · 12.93 |
| s5_high_value_customers | 222.25 · 1.33 | 0.27 · 210.94 | 21.27 · 8.57 |
| s6_store_category_mix | 887.87 · 0.92 | 1.03 · 51.42 | 86.33 · 9.34 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| s1_region | 1127.40 · 3.10 | 0.78 · 856.11 | 57.33 · 55.81 |
| s2_category | 558.22 · 3.17 | 0.51 · 11392.60 | 28.68 · 66.56 |
| s3_top_products | 1119.25 · 3.49 | 0.87 · 509.61 | 56.46 · 24.83 |
| s4_segment_discount | 1130.16 · 3.42 | 0.85 · 1378.98 | 57.34 · 57.85 |
| s5_high_value_customers | 562.69 · 4.00 | 0.55 · 1294.34 | 28.43 · 40.45 |
| s6_store_category_mix | 2246.03 · 4.06 | 1.88 · 274.43 | 115.74 · 44.54 |


## Live sales-full — qualification

Evidence: https://github.com/benor1470/dbMeter/actions/runs/52486205075/attempts/1

**QUALIFIED significant advantage**

Original correctness and capacity evidence: **passed**.

All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.

| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |
| --- | ---: | ---: | ---: | ---: |
| mixed/1 | 526.39 | 1.03 | 70.22 | **7.50×** |
| mixed/8 | 672.69 | 1.52 | 94.24 | **7.14×** |

Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.

Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type are unchanged; their correctness checks ran again in this run). They come from another VM of the same runner type:

- PostgreSQL: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:36:24Z, key a623774ecc9f)
- IRDB: https://github.com/benor1470/dbMeter/actions/runs/52149012919/attempts/1 (recorded 2026-12-27T18:36:24Z, key a293de9bc638)

### Query timings within mixed/1

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 87.47 · 8.83 | 0.22 · 973.94 | 11.87 · 18.18 |
| q2_category_rank | 44.52 · 0.68 | 0.08 · 5439.49 | 5.48 · 56.83 |
| q3_top_products | 89.52 · 1.90 | 0.18 · 235.00 | 11.92 · 14.97 |
| q4_segment_discount_rollup | 87.55 · 0.81 | 0.17 · 1282.34 | 11.75 · 43.52 |
| q5_high_value_customers | 43.53 · 1.61 | 0.05 · 385.59 | 6.00 · 7.49 |
| q6_store_category_mix | 173.81 · 2.78 | 0.36 · 119.81 | 23.38 · 9.86 |

### Query timings within mixed/8

| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |
| --- | ---: | ---: | ---: |
| q1_region_month | 112.46 · 74.75 | 0.23 · 4147.04 | 15.39 · 123.90 |
| q2_category_rank | 55.83 · 48.64 | 0.12 · 29097.98 | 7.74 · 169.98 |
| q3_top_products | 113.54 · 50.69 | 0.26 · 1064.96 | 16.10 · 109.57 |
| q4_segment_discount_rollup | 111.25 · 48.64 | 0.31 · 8742.14 | 15.37 · 290.81 |
| q5_high_value_customers | 56.05 · 51.71 | 0.12 · 1782.03 | 8.08 · 101.38 |
| q6_store_category_mix | 223.77 · 52.73 | 0.57 · 658.01 | 31.19 · 89.09 |



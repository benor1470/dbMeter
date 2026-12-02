# Reviewer requirement coverage

The original reviewer sources remain at `630fbb13be21bd4bbdf7afe4b438ce771a8b3fc0`.
Every campaign verifies the frozen normalized Java, adapter, SQL, properties,
data and expected-CSV manifest. Changes in `ci/` do not redefine those inputs.

The published beta.3 image with the read cache off and scoped Linux duplex
redirection met the original eight-client key lookup thresholds at both row
counts. The margins were 2.64× at 100K and 2.93× at 1M. The complete suite
scores all 16 cases and requires the same exact deployment proof across shards.
[Focused gate evidence](https://github.com/benor1470/dbMeter/actions/runs/46919210144).

| Requirement | Mandatory evidence |
| --- | --- |
| Original 500-row JDBC example | Six named checks on RAMSQL and native PostgreSQL: full row count, parameterized PK, ordered filtered CSV, INSERT update count, rollback visibility and aggregate count |
| Original size-scaling data | All six tables: 100, 512, 1K, 10K, 100K and 1M rows; all 24 named checks on each engine |
| Original fetch-all SQL | All six declared fetch-all queries consumed completely; every generated value, unique ID and exact row count verified on all engines, as a separate mandatory correctness job |
| Capacity beyond alpha.2 | Original 200-byte TEXT, nine-column and twenty-additional-table checks; never omitted from the decision |
| Original subset sales | 1M facts and five dimensions; all seven original checks, including the independent totals and six query CSVs |
| Original full sales | Actual 5M facts and five dimensions; all seven original checks, including joins, CTEs, windows, DISTINCT aggregates and ROLLUP |
| Native references | Pinned PostgreSQL and IRDB with all six original primary-key columns clustered; vendor adapter/dialects retained; IRDB vendor query cache enabled and disclosed |
| All 16 timed cases | 100K/1M PK/filter/top-N at 1/8 clients, plus both original weighted six-query sales mixes at 1/8 clients |
| Repeated measurements | Three 5s ramp / 15s warmup / 60s measurement trials per engine/case; fresh JVMs, rotating engines, one database engine active during timing |
| Unchanged significant-advantage gate | At least 2x the faster reference's median throughput, minimum RAMSQL trial above both reference maxima, p99 no more than 10% worse than either reference, zero errors |
| Provenance and completeness | Actual image/source/toolchain/driver hashes, server arguments, original input manifest, complete JUnit and JSON reports, hardware/pressure snapshots and same-run/attempt identity |

The legacy `z_gap_aggregates` query still executes. Its alpha.2 expectation of
an error is explicitly overridden to `COUNT(*) = 500` on both engines. No legacy
check is disabled; original files and SQL remain unchanged. The override and
exact commands are recorded in `original-jdbc-correctness`.

The 30 November consolidated candidate pins RAMSQL `c929d974` (product PR #137),
verified Sig 0.6.6 and ZPM archive `aa904f94` (SQL PRs #372 and #391–#395,
including planner/analytics/PK integration through `1dafda72`, bounded result
streaming, strict recovery and explicit PG16/PG18 tooling profiles). It includes the team's latest value storage, join,
capacity, protocol and locking work. It uses the hosted release capacity profile (32 tables, nine columns,
200-byte inline cells and integral version banks) and **no application read
cache**. It is a source qualification, not qualification of a later downloaded
release. Identical baseline/candidate pins avoid a redundant A/B build.
Sig's 0.6.7 source is merged; its release cycle follows consolidation. The
published SDK will be checksum-pinned and downstream qualification rerun.
IRDB retains its enabled vendor subquery cache. The restored reference is saved,
reloaded and checked after index construction; all original JDBC correctness
checks then run again. Missing index/cache/vendor provenance blocks the gate.

Completed full campaigns
[46257946653](https://github.com/benor1470/dbMeter/actions/runs/46257946653) and
[46277002165](https://github.com/benor1470/dbMeter/actions/runs/46277002165)
pass every original correctness job, including complete fetch-all through 1M
on all three engines at the unchanged normal workspace/result budgets. Their
full performance decisions remain **7/16**: do not merge this PR or claim an
overall advantage. These predecessor results do not qualify the new SDK/pin.

The preceding [completed full campaign](https://github.com/benor1470/dbMeter/actions/runs/46082654438)
tested RAMSQL main `17f3301e` / ZPM `61f24e5e`. It passed every original
correctness/capacity check and all six legacy checks on both engines, while only
7/16 timed cases met every advantage criterion. This is an uncached RAMSQL
baseline with the indexed, vendor-cached IRDB reference. It does not qualify the
newer SQL wave or transfer earlier cached/selected-query wins to the new pin.

The wave-6 local probe found the original 10K-row fetch-all query failing with
54000 WorkspaceCapacity at the normal 4,096 workspace / 2,048 result-row budgets.
The separate fetch-all job now blocks the overall decision until all six
original queries return their complete results. Its clients use a 1 GiB heap
for correctness; the timed trials keep 256 MiB. No SQL is paginated or rewritten,
and the server budgets are not raised to hide the failure.

The first actual hosted fetch-all run (46184086966) confirms RAMSQL's 10K,
100K and 1M queries return 54000 WorkspaceCapacity, while its original 24 size
checks and capability probes pass. PostgreSQL and IRDB pass through 100K, but
their 1M checks hit the original CheckRunner's hardcoded 100,000-row comparison
cap. That is checker evidence, not a database capacity failure. The CI-only
`FetchAllCorrectness.java` uses the unchanged reviewer's Config, Db driver loader
and JUnit writer to execute each engine's original scenario SQL and consume the
entire result. It checks `id`, `grp`, `val` and `name` against the frozen
generator's formula, rejects duplicate/missing/out-of-range IDs with a BitSet,
and never materializes its own result table. Its source hash and per-case actual
counts/values verdicts accompany the XML. It is a supplemental correctness
verifier, not a replacement timed benchmark or original 24-check runner.

Local real JDBC validation on native PostgreSQL 18.3 passes all six sizes through
1M and rejects two negative controls: a wrong 10K-table value and a deleted
million-table row. This verifies the checker; it does not qualify RAMSQL's
streaming or replace the new hosted evidence.

The completed predecessor run
[46185212564](https://github.com/benor1470/dbMeter/actions/runs/46185212564)
confirms all six complete results on both PostgreSQL and IRDB with the new
verifier. RAMSQL `608385af` still fails at 10K/100K/1M. All original size and
sales checks pass, while only 7/16 cases meet every advantage condition.

The new candidate streams eligible direct PostgreSQL projections using one
pinned snapshot and bounded owned batches. Local real JDBC tests pass every
value and exact count through 1M with one and four workers at unchanged
4,096 workspace/2,048 result-row budgets. Both profiles also pass the original
24 size checks and three capacity probes. Real libpq/socket tests pass 10K rows
with only three result rows/four workspace rows, text/binary portals, concurrent
snapshot mutations and cancellation/timeout/disconnect with stalled output.
The peer tests observe a stable unread socket window before interruption;
local one/four-worker runs retain 65,024 unread bytes and release SQL resources
before that output is drained. The final product commit strengthens this test;
its runtime and dependency manifest match the locally checked implementation.
Debug and ReleaseSafe core/wire/store contracts pass. This is local correctness
evidence, not a hosted performance result. General filtered/joined/sorted results,
SQL cursors and multiple simultaneous streaming scans per connection retain
their existing scope. Fresh all-engine fetch-all and the complete unchanged
performance decision must qualify this exact product pin.

The completed [streaming campaign 46257946653](https://github.com/benor1470/dbMeter/actions/runs/46257946653)
passes every original correctness suite and all six complete fetch-all results
on all three engines, at unchanged workspace/result budgets. It tests product
`e868cb6e` / ZPM `211aeee7`. Only 7/16 timed cases satisfy every advantage
condition; the full decision remains red. RAMSQL's single-client sales mixes
remain below IRDB, and primary-key lookups remain below the 2x target.

Separate product CI exposed detached read-only transaction Describe, extended
protocol idle bookkeeping and corrupt-final-WAL recovery failures. The new pin
fixes those boundaries with pure Sig shared recovery/Describe in ZPM and reactor
policy in RAMSQL. Debug/ReleaseSafe contracts pass, including complete-frame bit
corruption refusal without mutation and repair of incomplete appends. The real
ReleaseSafe server passes 77 persistence cases/2877 assertions, one/four-worker
idle/transaction timeouts and independent result streaming. Stock PG16/18 and
fresh hosted dbMeter qualification remain required for this new pin. Earlier
results do not qualify it or justify merging the benchmark PR.

Original fetch-all scenarios and the 512-row update mix are not part of the
established 16-case performance gate; this document does not claim their speed.
The legacy correctness job verifies updates and rollback. The separate 100M
capacity/recovery and SQL Server workflows are additional qualifications, not
substitutes for the reviewer suites or proof of general PostgreSQL parity.

Keep this PR unmerged until the complete fresh advantage decision is green.
Historical wins on selected queries, cached diagnostics and a passing release
matrix cannot establish this candidate's correctness or 2x performance.

The first merged-wave qualification retained two product integration failures: temporary namespace rollback (strict inventory 105/106) and public SERIAL defaults under stock pg_dump's empty search_path (PG16/18 durable lanes). This source pin consolidates the team's namespace fix with parse-only/failed-publication contracts and sequence-default deparsing. Fresh product CI must qualify those boundaries. The fetch-all job runs the original isolated data generator before setup; its earlier missing-loader failure is preserved and does not count as an engine query result.

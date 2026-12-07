# Live RAMSQL comparison

See [the current requirement-to-gate map](REQUIREMENTS.md) for the full reviewer
coverage and candidate. The original six-check JDBC example now also runs
against RAMSQL and native PostgreSQL before timing, including rollback and a
positive aggregate expectation replacing the documented alpha.2 gap assertion.

This workflow runs the original dbMeter Java implementation, SQL, workload
weights and independent expected CSVs against real RAMSQL, native PostgreSQL
and IRDB servers. No Java engine, adapter or query implementation is replaced.
It adds orchestration and presentation under `ci/`; the original example files
remain unchanged. Generated files are checked against tracked inputs after LF
normalization. Raw JDBC reports, checks, logs, hashes, versions, server arguments
and failures are retained as Actions artifacts.

The Actions job summaries highlight measured RAMSQL wins and show every declared
case, including losses and unscored/unsupported cases. **A highlighted row is
not permission to merge this PR or make a general README claim.**

## Running the original qualification

- Performance decisions use **CI measurements only**. Local execution remains
  useful for correctness and profiling; local throughput cannot qualify a
  candidate or a README claim. Campaign execution requires GitHub Actions.
  The gate also requires every suite to come from the same run, attempt and
  exact checkout; results from different machines/runs cannot be pooled.
- Apply the `full-dbmeter` label to a same-repository PR to run qualification
  on that revision. After merging, dispatch **Live RAMSQL comparison** with
  `qualification=true`. Qualification uses three
  trials, the original five-second ramp, 15-second warmup and 60-second measured
  phases, with fresh JVMs and rotating engine order on the same VM for each
  suite. Fork PRs receive no private driver secrets. Manual dispatch also
  supports shorter smoke runs. The advantage gate requires qualification.
- Each campaign records the Actions run URL/attempt, runner identity/image,
  CPU model/affinity, cgroup limits, RAM/swap and load/pressure snapshots before
  and after timed cases. CI reduces local interference but does not guarantee
  identical physical hardware; compare engines within each campaign, rather
  than attributing cross-run raw-QPS differences to a code change.
- RAMSQL's source/toolchain and vendor downloads are checksum pinned in
  `versions.json`. Update that reviewed file to qualify a different candidate;
  a floating `latest` build is never silently substituted.
- The supplied IRDB Java client is restored from five private repository secrets
  `IRDB_JDBC_PART_1` through `IRDB_JDBC_PART_5`, then SHA-256 checked. It is not
  committed, attached to a public release or included in result artifacts. The
  reviewer's private INI/password is never used: CI creates its own synthetic-data
  server configuration with the cache policy pinned in `versions.json` and the
  vendor's public lab defaults. The current reference uses `nocache=false`;
  indexes and saved/reloaded table counts are verified before the original JDBC
  checks and timing. The decision validates this reference provenance too.

## Testing the published RAMSQL binary

Source builds are the default. To test a published Linux x86-64 release,
set `ramsql.revision` to the exact source commit recorded in its release
manifest and set `ramsql.release` with these fields.

| Field | Value |
| --- | --- |
| `tag` | The immutable GitHub release tag in `SB0LTD/ramsql` |
| `version` | The manifest's RAMSQL version |
| `manifest_sha256` | The SHA-256 of the published `release-manifest.json` |
| `archive_sha256` | The Linux x86-64 archive SHA-256 |
| `image_sha256` | The binary SHA-256 from the target's hosted runtime evidence |

The installer verifies those three digests and requires matching successful
hosted runtime evidence for the exact image. The original three-engine
correctness and timing campaigns run as before. The paired source-build
diagnostic applies only to source builds because its control must share the
candidate's dependency and build configuration.

The full qualification uses the checksum-pinned ZPM loopback probe alongside
the RAMSQL release. The probe is built once and reused by each shard. Each
RAMSQL session opens in a temporary cgroup scoped to its PostgreSQL port.
The reports record IPv4 and IPv6 byte-order checks, the probe digest and the
attachment for each session. Both reference engines use their pinned native
configurations. The claim applies to same-host plaintext PostgreSQL.

The harness reads the selected binary's compiled table slot count. The first
six banks keep their original dataset budgets. Remaining slots receive one row
and two versions for the unchanged capacity probes and other empty tables.

## Fixed comparison matrix

| Suite | Dataset | Timed cases |
| --- | --- | --- |
| Size scaling | All original six tables, 100 through 1M rows | 100k and 1M PK lookup, filter and top-N; 1/8 clients |
| Sales subset | Original 1M facts and five dimensions | Original weighted six-query mix; 1/8 clients |
| Full sales | Actual 5M facts and five dimensions | Original weighted six-query mix; 1/8 clients |
| Cache-proof suites | BI star schema, 1M-4M sales rows | 14 parameterized BI templates, a new verified answer per execution; mix, scale, concurrency, skew and writes suites (below) |

Size scaling runs as six jobs, one per size and query kind (`pk`, `filter`,
`topn`). Each job times all three engines on its own VM, so the split changes
only the wall clock: about 25 minutes per job instead of 73. Because it is
still the longest suite, it runs once a day (the scheduled run, 02:17 UTC) or
when a dispatch sets `size_scaling`. Other runs gate on the sales suites, and
their decision says that size scaling was left to the daily run.

### Cache-proof mix

The original suites repeat a handful of fixed statements: top-N is one
statement, and filter has ten parameter values. Any result cache, or a summary
built for that one query, answers them without doing the work. The cache-proof
mix (`ci/cacheproof.py`, `ci/cacheproof_benchmark.py`) removes that option:

- 14 templates: cross join grids with LEFT JOIN, CASE pivots, top-N by margin,
  HAVING thresholds, nested `IN`, `IN`/`NOT IN` churn, a self-join before and
  after a cut date, a scalar subquery, `UNION ALL`, a day-by-region grid, a
  six-table star join, `COUNT(DISTINCT)`, a primary-key range and a
  customer lookup. Each execution picks one at random.
- Every parameter changes the answer: date windows, thresholds, ID ranges,
  brands, countries. They are not an always-true nonce that an engine could
  prove away.
- Each timed run (trial × client count) draws from its own pool of distinct
  parameter rows, so no row repeats against the same server process. If the
  measured execution count shows that a pool could have wrapped, the run is
  declared invalid; rerun with a larger `--pool`.
- Every execution is verified. The statement returns `ok = 1` only if the
  template's row count and two checksums match a fingerprint carried in the
  same parameter row. numpy computes the fingerprint from the generator's
  formulas, independently of every database. The checks also compare complete
  results for three rows per template.
- IRDB runs twice: as the reviewers configured it (subquery cache on, the
  reference for the ratio), and with `nocache=true`. Its subquery cache can
  reuse the parameter-independent parts of a query (dimension joins, grids),
  so the gap between the two shows how much of IRDB's speed comes from that.

The cache-proof workload runs as five suites, each in its own job so that each
gets a whole runner (a standard GitHub runner has 16 GB and 4 vCPUs, not enough
for all of them in one job):

| Suite | What it adds |
| --- | --- |
| `mix` | 1M sales rows, 1 and 8 clients; also the first 20 s after loading, one client, before anything (even the checks) touched the data |
| `scale` | 4M sales rows, 8 clients: an engine that really scans slows down about 4×, one that uses an index or precomputed work does not |
| `concurrency` | 24 and 48 clients on the same 4 vCPUs: queueing and tail latency (RAMSQL is configured for 56 clients) |
| `skew` | 80% of the sales on 1% of the customers, half of them in 3 of the 300 stores; customer lookups hit the hot customers half of the time |
| `writes` | 8 readers while 2 clients keep updating `sales` and `customers` to their current values: every table version changes, so no cache survives, yet every read still has a verifiable answer. PostgreSQL and RAMSQL only: IRDB does not support changing data |

Skewed data is the generator's data with the customer and store of each row
reassigned by a fixed formula (`ci/cacheproof.py`); the sales files and their
fingerprint results are rewritten before any engine loads them.

### Results in git, and engines that did not change

Every run (except pull requests from forks, whose token is read-only) commits
its gate decisions and summaries to the `benchmark-results` branch
(`ci/results_branch.py`): `runs/<date>-<run id>/` with a `manifest.json`, and
`history.csv`, one line per run with the gate outcomes and the 8-client
cache-proof throughput of each engine. Raw reports stay in the run's artifacts.

The cache-proof job also keeps each engine's result under a key,
`cacheproof/<engine>/<key>.json`. The key hashes everything that can change that
engine's result: its pinned version or exact binary and its driver, the harness,
generator and dbMeter sources, the workload settings, and the runner class with
its CPU count and memory. When a stored result has the same key, that engine is
not run again; the summary marks it as reused and links the run that measured
it. A result with any issue is never stored. Run the workflow with
`cacheproof_rerun` to measure every engine anyway. The comparison then mixes
runs on different VMs of the same class, so a small difference between engines
is within VM noise; the original suites, which compare engines on the same VM,
always run every engine.

Each suite must pass all its original data checks on all three engines. The
size suite also retains the original RAMSQL 200-byte text, 9-column and 20-table
capability probes as explicit merge blockers, separate from the data checks.
Their failure does not prevent displaying valid small-read timings. No capacity
probe or full-query failure can disappear from the overall advantage decision.

RAMSQL's old full-suite sample schema is bypassed: PostgreSQL generates the real
data, which is copied through the original `CopyToIrdb` utility and exact CSV
export/50-row SQL batches into RAMSQL. The full data transfer checks table counts
and retains hashes, not raw data. Full-suite IRDB uses the original dialect
files. The subset's sole SQL adaptation removes `DATE` from two ISO literals for
IRDB, matching its existing full-suite dialect; expected CSVs stay unchanged.
The generated RAMSQL loaders begin with unconditional `DROP TABLE` statements
that the examples normally continue past on an empty server. CI omits only that
known missing-table prelude in an ephemeral transfer copy, records both hashes,
and runs every unchanged CREATE/INSERT with `ON_ERROR_STOP` enabled. Original
loaders are untouched; later/unrelated DROP statements are rejected.

Setup and correctness may have two services resident for data transfer. Every
server stops before timing. Timed cases run with **one database engine active**;
RAMSQL uses the runner's available CPU affinity, up to its eight configured
workers, and both references retain their normal engine settings.
PostgreSQL uses Docker **host networking**, not a bridge/forwarded port: all
three JDBC connections traverse the same host-loopback boundary. Earlier setup
debug runs using a forwarded port are not qualifying performance evidence.
RAMSQL's hosted release capacity profile is explicitly pinned in `versions.json`;
no narrower binary is substituted to fit CI.
These are memory-resident read comparisons, not a durable-write benchmark.

Standard public Linux runners provide 16 GB RAM and four vCPUs; private runners
provide 8 GB and two vCPUs. The repository is now public. Attempt 2 of run
40859947997 reports 16,760,344,576 bytes and four CPUs, loads the original full
5M dataset, and retains its four RAMSQL SQL-feature failures. Full-data admission
does not establish full SQL qualification. An existing larger Linux runner can
be selected through repository variable `RAMSQL_BENCHMARK_RUNNER`. The workflow uses
RAMSQL's actual native capacity admission, captures its machine budget and
reports rejected reservations as gaps; it imposes no fixed RAM-size threshold.
The dataset is never shrunk.
This prevents a small hosted-runner screen from being presented as 5M/100M
production qualification. See [GitHub runner specifications](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).

## Optimization diagnostics while SQL gaps remain

Separate `diagnostic-sales-subset` and `diagnostic-sales-full` jobs retain all
original full-suite checks, then independently check the existing region and
segment/discount cases plus their original totals check on every engine.
Only when those checks pass do they time those two unchanged query files with
1/8 clients, three original-duration trials and rotating engine order. They use
the original 1M/5M datasets respectively; a full-data capacity rejection remains
visible and never becomes a smaller-dataset result.

Diagnostic artifacts are named `diagnostic-*`. The all-case gate downloads only
`live-*`, and explicitly rejects diagnostic campaigns. Selected-read tables
therefore support optimization decisions without hiding the remaining SQL gaps
or granting permission to merge. Neither Java/adapters nor original example
SQL/data/expected CSV files are changed.

## Same-runner candidate/control experiments

The paired sales job runs a separately pinned RAMSQL baseline and
candidate on one VM in AB / BA / AB order. The matrix omits this job when the
two source specifications are identical. Both artifacts must have identical
toolchain pins and build arguments. By default their dependency manifests must
also have identical hashes. For a ZPM-only experiment, pin each exact manifest
hash with `paired_dependency_manifests` in `versions.json`. For the typed
group experiment the two server commits differ only by the opt-in and changelog;
the dependency includes the same sparse-predicate path in both variants.

Each variant/pair loads fresh original sales data and passes all seven original
checks before timing the original weighted mix and an explicitly pinned
original focused case at 1/8
clients. Every timing uses the original 5s ramp / 15s warmup / 60s measure and a
fresh JVM. Paired ratios, all three trial ranges, p99, raw histograms and runner
pressure snapshots are retained. Partial, reordered, erroring or mismatched
binary/source trials are not scored. No local throughput run supplies evidence.

Paired artifacts are named `paired-*`, declare `diagnostic_only=true` and
`merge_allowed=false`, and never enter the unchanged all-engine advantage gate.
They isolate an execution change without turning a selected-case improvement
into permission to merge or claim universal superiority.

`versions.json` pins `paired_focus` to an original scenario in `paired_suite`.
Supported suites are `sales-subset` (1M fact rows, the default) and `sales-full`
(5M fact rows).
The first experiment used top-products for typed multi-aggregation; the next
uses segment/discount for dimension group IDs. Changing the diagnostic focus
does not change any original SQL, expected CSV, weighted mix or advantage-gate
case. The focused scenario and all trial settings remain in every report.

## Evidence for a performance claim

The **Require complete significant-advantage evidence** job fails unless all three
suite artifacts, all original checks/capability probes and every declared case
qualify. For each case RAMSQL must:

1. Complete three original-duration trials with zero SQL errors and consistent
   source/input/binary provenance.
2. Reach at least **2× the median throughput of the faster reference**.
3. Have its lowest throughput trial exceed both references' highest trial.
4. Have median p99 latency no more than 10% worse than either reference.

Rates use actual recorded measured windows, including drain time. Mixed queries
must all execute successfully. Missing engines, reports, trials, scenarios,
checks, memory capacity or unsupported SQL fail closed. Three trials establish
a bounded reproducible gate, not a statistical confidence interval or superiority
over every possible SQL workload.

Use a passing qualification run for an overall README advantage claim or badge.
Review the exact candidate hash, hardware, all tables and `advantage-decision`
artifact. Cite the run and scope the claim to the measured matrix, deployment
and durability profile. The workflow publishes evidence with read-only
repository permissions.

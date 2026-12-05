# Session notes - 2026-12-04 (RAMSQL 0.4.3 on the BI suite)

- RAMSQL main 51ac1ea ("Prepare RamSQL 0.4.3", PR #151; no tag/CI release yet, newest tag ci-v0.4.2-run.47180092210.1).
  Needs Sig 0.6.7 (`tools/sig/sig-0.6.7-zig0.17.0.659265f-x86_64-windows`, zip sha256 checked against
  toolchains/sig-0.6.7-release-manifest.json). Build in tools/ramsql (run its tools scripts WITHOUT `python -I`):
  `python tools/prepare_sig_runtime.py --installed-lib <sig>/lib --output .sig-cache/prepared-sdk-067`,
  `$env:SIG_LIB_DIR=".sig-cache/prepared-sdk-067/lib"`, then the RELEASE options (release.yml):
  `sig build -Doptimize=ReleaseFast -Dtarget=x86_64-windows -Dintegral-version-banks=true -Dtables=32 -Dcolumns=9 -Dtext-bytes=200 -Dlink-libc=false`
  -> `tools/ramsql-bin/0.4.3-51ac1ea-release/ramsql.exe`. Plain `sig build` defaults are 8 tables x 8 columns
  (bi `sales` has 9 columns -> load fails); that dev build is `tools/ramsql-bin/0.4.3-51ac1ea/` (unused).
- start_ramsql.ps1 now pads --table-rows to the build's slot count from `--capabilities` (must match exactly).
- lib.ps1 Enable-KeepAwake was broken (0x80000001 is a negative int in PowerShell) -> run scripts threw at once; fixed.
- Baselines (run_baselines.ps1) run for the cacheproof mix: PG 2.0/6.2/6.0/6.2 q/s, IRDB 85/233/245/250 at 1/8/32/48.
- RAMSQL 0.4.3 (Windows; the 0.4.3 PK fast path is Linux-only): checks 24/24, 0 wrong of 1,045 verified, 0 errors
  (48 users no longer reset connections). q/s 2.4/3.0/9.2/1.9 at 1/8/32/48 (PG 2.0/6.2/6.0/6.2). Read/write: audits
  exact, 70% of transfers still fail with 53200 versions_per_table. Full table: results/latest_comparison.md.

# Session notes - 2026-12-01 (prepared: newest RAMSQL vs PG/IRDB workflow; nothing run yet)

- Usual workflow from now on: new RAMSQL build -> `examples\bi\run_ramsql.ps1 -Exe <ramsql.exe>`; it runs everything and
  writes results/latest_comparison.md (compare.py). Old RAMSQL builds matter only as "change from previous build".
- TODO before the first comparison: run `examples\bi\run_baselines.ps1` once (PG + IRDB on the new mix; data already loaded).
- Default BI mix is now the cache-proof 19-query mix (bi.sql=sql-nocache, + p01/p11/p12). Validated 2026-12-01 with
  short runs: PG 19/19 and IRDB 19/19 correct, 0 errors. NOT yet run on RAMSQL (new derived-table forms of q05/q09/q10).
- IRDB bug: q05/q09 fail with ANY bound parameter ("...Table _tempx... which has been shredded"), wherever the parameter
  is placed -> sql-nocache-irdb/ runs them unbusted (tag not_busted). Inlined q10 with a correlated subquery took 81 s
  on PG -> nocache-src/q10_best_store.sql joins the region maximum instead.
- run_load.ps1 writes reports/bi/<engine>/<timestamp>-<variant>/ (never overwrites); compare.py uses the newest such
  session per engine. collect.py now also writes results/all_checks.csv; old runs are variant "classic".
- Dashboard refresh after new runs: `python -I results/compare.py --dashboard reports\dashboard`, then re-upload
  bi_users/bi_queries/rw_invariant/checks to https://claude.ai/artifact/LHVYjKLbABMT5c4biNH9bH.

# Session notes - 2026-12-01 (results history, cache tests)

- ALL results go to results/all_runs.csv (tracked): `python -I results/collect.py` after any run (run_load.ps1 does it).
  Label RAMSQL runs (RAMSQL_LABEL / run.databaseLabel) or they show as "RAMSQL (unlabelled build)".
- Dashboard: https://claude.ai/artifact/LHVYjKLbABMT5c4biNH9bH (built from reports/dashboard/build_data.py CSVs).
- The BI mix: each user picks one of 16 queries at random per execution; 15 have fixed text, so result caches matter.
  Cache tests: sql-nocache/ (make_nocache.py adds an always-true `s.id <> :{$rand}` to every sales scan) and
  parameterized p01/p11/p12/q16 whose answer changes per parameter (expect.column, per-value expected files).
  - PG: no change. IRDB (nocache=true): within 5-15%, no result cache; IRDB cannot bind params inside a CTE
    (q05/q09/q10 nocache error). RAMSQL: q10 0.8 -> 162 ms and q05 41 -> 397 ms when busted (it reuses
    CTE/subquery results across identical statements); p11/p12 stay ~3 ms with varying answers, all correct.
  - Param mix, 0 wrong everywhere: 8 users PG 21.6 q/s, RAMSQL 25.7, IRDB 796.

# Session notes - 2026-11-30 (BI workload, 3 engines, verified under load)

- New `examples/bi` (see README): 2M-row star schema from CSV (gen.py, Python oracle), load.ps1 per engine,
  run_load.ps1 (1/8/32/48 users + read/write invariant), summarize.py -> reports/bi/summary.txt.
- dbMeter now verifies every load execution with `scenario.<name>.expect.csv` (`wrong` column) and supports
  `include=` in configs. Run one server at a time; RAMSQL via examples/bi/start_ramsql.ps1 (needs UTC client).
- Correctness: PG 24/24, RAMSQL 24/24, IRDB 22/24 (no correlated EXISTS, no CROSS JOIN followed by LEFT JOIN).
  Zero wrong results in 918k (PG), 208k (IRDB), 135k (RAMSQL) verified executions.
- BI mix q/s at 1/8/32/48 users: PG 2.0/5.6/5.6/5.7, IRDB 79/212/217/230, RAMSQL ~3 at all counts except 32
  (bimodal: ~11-12 q/s or ~2.7 on the same server), 48 users -> 2.1 q/s + connection resets (08006).
- Read/write: PG 30k transfers/s, audits always exact; RAMSQL audits always exact but 78% of transfers fail with
  53200 versions_per_table on a 100-row table; IRDB cannot run UPDATE through jirdb (server null reference).
- Dialect notes: IRDB reserves `balance` and `total`; RAMSQL allows at most 9 entries per SELECT list.

# Session notes - 2026-11-30 (RAMSQL 0.3.0-beta.3 re-test)

- Tested the CI artifact of SB0LTD/ramsql Release matrix run 46498718075 (PR #137, commit 5d41559, source rev 6cc1f3e):
  `tools/ramsql-bin/beta3-5d41559/ramsql-0.3.0-beta.3-x86_64-windows/ramsql.exe` (zip sha256 verified against the run).
- **Windows build rejects named client time zones** (FATAL 22023 for Asia/Jerusalem): run dbMeter with
  `DBMETER_OPTS=-Duser.timezone=UTC` and psql with `PGTZ=UTC` (or supply zone data via `--timezone-dir`).
- `--table-rows` must list all 32 slots (shorter -> bare InvalidServerOptions); `--table-versions` rejected for every value tried.
  Layouts used: size-scaling `100,512,1000,10000,100000,1000000` + 26x4096 (~10 GB); 1M subset `64,256,64,1024,65536,1000000`
  + 26x64; 5M sales `16,256,64,1024,65536,5000000` + 26x64 (~30 GB: stop other servers first; only 1 read worker).
- One transaction <= ~1M rows (tx_writes): `examples/sales-agg/load_ramsql_full.ps1` COPYs the 5M PG data in 1M chunks;
  `examples/sales-agg/ramsql-full.properties` runs the unchanged PG queries. RAMSQL run labels come from `RAMSQL_LABEL`.
- Results (reports/size-scaling-beta3, sales-subset-beta3, sales-agg-beta3; `iso-summary.txt` has the isolated table):
  - Correctness: size-scaling 27/27, 1M subset 7/7, full 5M sales 7/7 (PG + IRDB also 7/7).
  - Isolated 8 clients @1M rows: PK 216k/s (PG 126k), filter 9.1k (PG 110), top-N 7.9k (PG 70), fetch-all 3/s (PG 12).
    Fetch-all is 4-7x slower than PG from 10k rows up; every RAMSQL series dips ~2x at the 512-row table.
  - Sales mix 8 clients: 1M subset RAMSQL 1,258 q/s vs PG 17.5; 5M IRDB 193, RAMSQL 120, PG 2.4.
  - >16 clients now get FATAL 53300 instead of a TCP reset.
- Report updated (new "Update 2026-11-30" section + chart): https://claude.ai/artifact/AWgGhdYzxmopCmaWHtwbhc
- All servers stopped at the end except the PostgreSQL service (stopping it needs admin).

# Session notes — 2026-10-26 (RAMSQL 0.3.0-beta.1 re-test)

- RAMSQL tested: **0.3.0-beta.1**, built from branch `release/beta-usability` (52da327) with Sig 0.6.4
  (`tools/sig/`): `sig.exe build -Doptimize=ReleaseFast` in `tools/ramsql` (clone now on local branch `beta-usability`).
  Binaries: `tools/ramsql-bin/beta1/ramsql.exe` (stock profile), `tools/ramsql-bin/beta1-w100k/ramsql.exe`
  (`-Dwork-rows=100000 -Dresult-rows=4096`), `tools/ramsql-bin/a4/...` (published alpha.4).
  `-Dwork-rows=1000000` builds a 2.3 GB .exe that Windows won't load (workspace is static image data).
- Start: `ramsql.exe --memory --insecure-local --port 5433 --rows 1000000` (commits ~19 GB: ~19 KB per row slot,
  every table gets the full budget). `ramsql.exe --capabilities --rows N` prints all budgets.
- Load limits: <=512 expression nodes per statement (~100 rows x 4 values, ~50 x 8) and 16 KB per query packet
  (bigger closes the connection). gen.py scripts now emit batched multi-row INSERTs (100 / 50 rows).
- `examples/size-scaling/run_all.ps1` now takes `-Databases pg,ramsql -OutName <dir>` and has an isolated
  per-query phase. Results: `reports/size-scaling-beta1/` (iso-*.txt = isolated runs).
- New `examples/sales-agg-subset/` (1M sales rows, SQL subset both DBs run; `gen.py` computes expected results).
  Results: `reports/sales-subset/`. PG passes 7/7; RAMSQL stock 1/7, work-rows-100k build 3/7.
- `reports/ab-versions/`: alpha.2 vs alpha.4 vs beta.1 on the 512-row table, same machine.

Key findings:
- Correct everywhere results fit; no silent truncation any more (beyond-budget -> 54000 errors).
- PK lookup regression: 8 threads alpha.2 84k/s -> alpha.4 52k/s -> beta.1 35k/s (PG 77k). 1 thread:
  alpha.2 26k, beta.1 19.5k, PG 15.3k. beta.1 peaks ~50k at 4 clients and drops at 8.
- top-N much faster (512 rows: 2.7k -> 21k/s); 1M-row top-N ~= PG (21 vs 20 q/s). Filter scans 3-9x slower than PG
  under 8 clients (single reactor). Results > 512 rows fail in the stock build (fetch_all >= 1000, 1M filter).
- 3-way joins materialize the unfiltered intermediate join -> WorkspaceCapacity on 1M rows even with selective WHERE.
- s3/s5 (CTE + GROUP BY): 1 client RAMSQL 130/190 ms vs PG 95/405 ms; 8 clients PG 3-4x more throughput.
- >16 connections still get a TCP reset (no 53300 error). No to_char/date_trunc/extract/ROUND, windows, ROLLUP.

# Session notes — 2026-10-23

Handoff for the next session. README.md has the tool reference; this file has the state and what's next.

## State

- **dbMeter** (Java 11, no deps) works: `info`, `check`, `load`, `merge`, `compare`. Build: `./build.ps1`
  → `build/dbmeter.jar` (+ `build/irdb-jdbc.jar` when `drivers/jirdb-*.jar` is present).
- Git repo: https://github.com/benor1470/dbMeter (private, branch `main`). `.gitignore` covers `build/`, `reports/`, `drivers/*`, `tools/`.
- Servers were **shut down** at the end of the session (PostgreSQL service left running, it was already running).

## Databases and how to start them

| DB | Where | Start | Connect |
|---|---|---|---|
| PostgreSQL 18.3 | Windows service `postgresql-x64-18` | already running | localhost:5432, user `postgres`, password `1` (configs default to it via `${env:PGPASSWORD:-1}`) |
| InMemory.Net IRDB | `tools/irdb/irdb_files/irdb_core10/` (.NET 10 build) | `irdbServerConsole.exe irdb.ini` from that dir | port 5060, user `default`, password `!TopSecret`; `irdb.ini` has `nocache=true` (subquery cache inflated q5 ~10×) |
| RAMSQL 0.3.0-alpha.2 | `tools/ramsql-bin/x64/ramsql-0.3.0-alpha.2-x86_64-windows/ramsql.exe` | `ramsql.exe --memory --insecure-local --port 5433` | `jdbc:postgresql://127.0.0.1:5433/ramsql`, user `postgres`, empty password, `sslmode=disable` |

- RAMSQL source clone: `tools/ramsql` (github.com/SB0LTD/ramsql, accessed with the user's git credentials; `gh` CLI not installed).
- IRDB data saved in `tools/irdb/data` (databases `sales_agg`, `size_bench`; reload automatically on connect).
- RAMSQL is in-memory: data is gone after shutdown. Reload with the example's setup / `run_all.ps1`.

## IRDB JDBC adapter (`irdb-jdbc/`)

Wraps the vendor's Java client `drivers/jirdb-2025-02-02.jar` (needs `drivers/fastutil-8.5.15.jar`).
URL `jdbc:irdb://host:5060/<db>`. `dbmeter.irdb.CopyToIrdb` copies tables from any JDBC source into IRDB.
IRDB quirks: no SQL comments (adapter strips them), prepare fails without `?` params (adapter runs those as plain
queries), no ROLLUP / to_char / DATE literals / NULLS LAST / windows over CTE columns, `rows` reserved,
alias `month` comes back as `m`.

## Examples and results (`reports/` is git-ignored but kept on disk)

- `examples/sales-agg` — 5M-row aggregation suite, independent expected results (`gen_expected.py`).
  PostgreSQL: run `check` first (builds data). IRDB: copy from PG with CopyToIrdb (command in `irdb.properties`).
  Result: PG 2.5 q/s, IRDB 170 q/s, RAMSQL 0 (no joins/aggregates). `reports/compare-agg/`.
- `examples/ramsql` — point-query workload in RAMSQL's SQL subset; `reports/compare-point/`.
- `examples/size-scaling` — table sizes 100..1M on all three DBs. `gen.py` generates configs/data/expected,
  `run_all.ps1` runs everything (needs a FRESH RAMSQL), `summarize.py` → `reports/size-scaling/results.json`.
  Isolated 512-row runs (one query at a time) were run by hand: `reports/size-scaling/runs/iso-*`.

## Key findings (RAMSQL)

- Stores max 512 rows/table (row 513 → `RowCapacity` 54000); queries then silently answer from 512 rows.
- At 512 rows: PK lookup ≈ PostgreSQL (119k vs 126k ops/s), top-N sort 10× slower (7k vs 68k), mixed 19k vs 63k
  (single reactor thread: one sort blocks all connections).
- Fails: 200-byte TEXT, 9 columns, >8 tables, 32 connections (socket abort), `isValid()` false (empty-query ping →
  Syntax error), `SHOW TRANSACTION ISOLATION LEVEL` unsupported.
- Report for the RAMSQL developer (Claude Docs, private until shared):
  https://claude.ai/artifact/AWgGhdYzxmopCmaWHtwbhc — "RAMSQL Table-Size Scaling Report".

## Possible next steps

- Share/send the report; optionally open a GitHub issue on SB0LTD/ramsql (ask the user first).
- Add the isolated per-query 512-row runs to `run_all.ps1` so the report's chart is reproducible in one command.
- Re-test when RAMSQL ships aggregates or a larger row capacity (rerun `examples/sales-agg` + `size-scaling`).

- dbMeter ideas not done: publish metrics to a DB table for multi-machine runs (today: shared folder + `merge`),
  CSV-driven data load command for RAMSQL (today: generated single-row INSERT scripts).

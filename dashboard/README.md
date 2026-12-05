# dbMeter Benchmark Lab

Run this from the checkout with Python 3.11 or newer. The dashboard opens on
loopback and includes the verified 0.4.3 release comparison.

```sh
python dashboard/server.py --port 8077
```

Open [the dashboard](http://127.0.0.1:8077). For dispatch and live CI reports,
install the GitHub CLI and sign into an account with Actions access to
`benor1470/dbMeter`. Select **Configure run**, choose the workload, duration and
client counts, then start the CI run. **Run history** lists Actions runs and
the independent BI measurements checked into `results/`.

## Workloads

| Workload | Traffic | Engines |
| --- | --- | --- |
| Customer service reads | Weighted prepared customer lookups and parameterized store drilldowns. Each result is compared with its independent expected CSV. | RamSQL, PostgreSQL, IRDB |
| Retail analytics | The existing 19-query BI mix, including joins, rollups, ranking and subqueries. The standard and sustained profiles use 2M sales rows. | RamSQL, PostgreSQL, IRDB |
| Durable transfers | Committed two-update transfers and concurrent audits over 100 accounts. Verify the conserved balance during the run and after each window. RamSQL uses its WAL. PostgreSQL verifies synchronous commit, fsync and full-page writes. | RamSQL and PostgreSQL. IRDB does not offer SQL transactions. |

Choose 1, 4, 8, 16, 32, or 48 clients. Smoke measures one 12-second trial per
engine and client count on a 200K-row sales dataset. Standard measures three
60-second trials. Sustained measures three 180-second trials. Startup, seed
loading, ramp-up and warmup precede timing. Each engine sees the same generated
data and concurrency on its assigned runner. Engines run in rotating order,
with only the timed engine serving requests during each window. The PostgreSQL
and RamSQL read profiles use ordinary plaintext loopback, while the original
qualification snapshot records the deployment tested in that run.

IRDB uses the pinned reference and its configured subquery cache. The BI adapter
uses the repository's IRDB-compatible SQL. Its Q05 and Q09 use the unparameterized
forms because the driver does not accept bound values in those queries. Every
read result is checked including the parameterized expected results elsewhere
in the mix.

The dashboard shows median throughput across valid windows and p95/p99 for each trial.
An incomplete comparison shows the underlying window, mismatches, missing
scenarios and SQL errors rather than awarding a lead. Completed tests expose
the original Actions evidence, raw reports, engine pins, row counts, dataset
checksums and host information. Throughput runs execute in GitHub Actions.

### CLI dispatch

```sh
gh workflow run ramsql-live-benchmarks.yml -R benor1470/dbMeter \
  --ref ui/production-benchmarks \
  -f production_workload=analytics -f production_profile=standard \
  -f production_clients=1,8,32 -f request_id=retail-analytics
```

The included published comparison comes from the
[original qualification on release 0.4.3](https://github.com/benor1470/dbMeter/actions/runs/47433913142).
The original 2× qualification has frozen JDBC inputs. To repeat it with those
exact inputs, dispatch the same workflow with `--ref ci/ramsql-043-published`
and `-f qualification=true`. The production profiles use the newer BI harness
and show their timings alongside per-workload correctness checks.

## Run on this machine

Choose **This machine** under **Configure run**. Select the workload, measurement
plan and client counts. Use **Smoke** with one client for a quick installation
check. For read workloads, leave **Include IRDB** checked to compare all three.
The dashboard shows the current stage, completed measurement windows and the
live JDBC log. **Stop run** cancels the active work and stops the benchmark's
servers. **Run history** reopens local results after a page refresh. GitHub CLI
authentication is only needed for the GitHub Actions controls.

Local execution requires an x86-64 Linux machine or WSL2 on Windows, Python
3.11+, a JDK 11 or newer, and an installed PostgreSQL server and client. The
runner starts a fresh PostgreSQL cluster on a private loopback port and records
its installed version. It downloads the pinned RamSQL release and public
drivers and verifies their checksums. To include IRDB, install the .NET 10 runtime
in the same Linux environment and provide the pinned vendor JDBC jar in
`drivers/jirdb-2025-02-02.jar` or via `--irdb-driver`.

On Windows, start the dashboard using Windows Python from the checkout. Use
`--wsl-distribution Ubuntu` if the default distro is different. If the JDK,
PostgreSQL tools or .NET are installed outside the distro's normal `PATH`, pass
`--tool-dir` once per extra Linux executable directory. `--irdb-driver` takes
a path on the machine running the dashboard, including a Windows path.

Local measurements are labeled **Local**, with the platform and engine versions
in the JSON export. Results and logs live under `reports/local/<run-id>/`.
Generated data, the PostgreSQL cluster and the RamSQL WAL for each local run are
in `~/.cache/dbmeter-local/<run-id>/` in Linux or WSL. Only one local benchmark
runs at a time.

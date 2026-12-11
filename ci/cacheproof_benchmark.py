"""Cache-proof comparison: PostgreSQL, DuckDB, ClickHouse, IRDB and RAMSQL on 14 BI templates with a fresh, verified answer per execution.

Every timed execution binds a parameter row that no other execution against the same server process used: each
(trial, client count) run reads its own disjoint pool (ci/cacheproof.py), and the run is declared invalid if the
measured execution count shows the pool could have wrapped. The parameters change the answer, and every answer is
checked against a fingerprint computed independently with numpy, so neither a result cache nor a summary built
for one fixed query can produce a correct answer without doing the work.

Data, loading and servers are those of the BI suite (ci/bi_benchmark.py, examples/bi): one engine active at a
time. Results: reports/cacheproof/<suite>/summary.{json,md}, the raw dbMeter reports beside them, and the job summary.

    python ci/cacheproof_benchmark.py --suite mix --profile qualification

Suites, each in its own CI job so that every one gets a whole runner (16 GB, 4 vCPUs on a standard GitHub runner):
    mix          1M sales rows, 1 and 8 clients, plus the first 20 s after loading with nothing warmed up
    scale        4x the data (4M rows), 8 clients: an engine that really scans slows down about 4x
    concurrency  24 and 48 clients on 4 vCPUs: queueing and tail latency (RAMSQL is configured for 56 clients)
    skew         80% of sales on 1% of the customers, half of them in 3 stores, 8 clients
    writes       8 readers while 2 clients update sales and customers to their current values, so every read
                 still has a verifiable answer while every table version changes. PostgreSQL and RAMSQL only:
                 IRDB does not support changing data.
    capacity-8m, capacity-16m, capacity-32m
                 how much data each engine holds and answers on the runner it is given (PostgreSQL, DuckDB, IRDB,
                 RAMSQL; 8 clients). An engine that cannot start, load or finish is the result, with its reason.
    heavy        50M rows, 1 and 16 clients: not in CI, it needs a ~48 GB machine.

Above 4M rows, examples/bi/gen.py (which holds every row in Python lists) writes the dimension tables and the first
4M sales rows only; the oracle, whose rows are the same functions of the id, streams every sales file, and the two
must agree on those first rows. The oracle itself needs a few hundred MB at any row count (ci/cacheproof.py).
"""
import argparse
import random
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bi_benchmark as bi  # noqa: E402
import cacheproof  # noqa: E402


def percentile(histograms, pct):
    from evidence import percentile as merged
    return merged(histograms, pct)

ROOT = bi.ROOT
RUNTIME = bi.RUNTIME
OUT = ROOT / 'reports/cacheproof'
ENGINES = ('postgres', 'duckdb', 'clickhouse', 'irdb', 'irdb-nocache', 'ramsql')
LABELS = {'postgres': 'PostgreSQL', 'duckdb': 'DuckDB', 'clickhouse': 'ClickHouse', 'irdb': 'IRDB',
          'irdb-nocache': 'IRDB, no subquery cache', 'ramsql': 'RAMSQL'}
# IRDB runs twice: as the reviewers configured it (subquery cache on), and with nocache=true, which shows how much
# of its speed comes from reusing parameter-independent parts of a query. The gate compares with the first.
# DuckDB and ClickHouse are the analytical engines RAMSQL competes with; PostgreSQL runs tuned (bi.pg_settings).
REFERENCES = ('postgres', 'duckdb', 'clickhouse', 'irdb')
SETUPS = {
    'postgres': 'tuned for this machine (plan_cache_mode=force_custom_plan, JIT off, memory and parallel workers '
                'sized to it), indexes on sales(date_key) and sales(customer_id, date_key)',
    'duckdb': 'embedded in the dbMeter JVM through its JDBC driver: no network or wire protocol, which favours it',
    'clickhouse': 'Docker, image defaults, MergeTree tables sorted by their primary key, JDBC over HTTP',
}
SUITES = {
    'mix': dict(title='Mixed templates, 1 and 8 clients', sales_rows=1_000_000, clients=(1, 8), pool=20000, cold=True),
    'scale': dict(title='Four times the data (4M sales rows), 8 clients', sales_rows=4_000_000, clients=(8,), pool=6000),
    # Capacity: how much data each engine holds and answers on the machine it is given (the standard 16 GB, 4-vCPU
    # runner in CI). An engine that cannot start or load is a result, not an invalid run. The pool shrinks as the
    # data grows (fewer, slower executions per trial), which keeps the oracle's work near the scale suite's.
    **{f'capacity-{rows // 1_000_000}m': dict(
        title=f'Capacity: {rows // 1_000_000}M sales rows on the given machine, 8 clients', sales_rows=rows,
        clients=(8,), pool=24_000_000_000 // rows, capacity=True, engines=('postgres', 'duckdb', 'irdb', 'ramsql'))
       for rows in (8_000_000, 16_000_000, 32_000_000)},
    'concurrency': dict(title='24 and 48 clients on the same 4 vCPUs', sales_rows=1_000_000, clients=(24, 48), pool=20000),
    'skew': dict(title='Skewed data: 80% of sales on 1% of customers, half in 3 stores', sales_rows=1_000_000,
                 clients=(8,), pool=20000, skew=True),
    # Not in the CI matrix: it needs a ~48 GB machine. 50M rows is what RAMSQL's dense storage holds in ~40 GB
    # (ramsql --machine-capacity: 21.6 GB at 25M, 40.0 at 50M, 76.6 at 100M); one client shows how fast each engine
    # scans alone, 16 saturate the CPUs. Pool: each execution reads millions of rows, so few run per trial.
    'heavy': dict(title='Heavy scans: 50M sales rows (~40 GB in RAMSQL), 1 and 16 clients', sales_rows=50_000_000,
                  clients=(1, 16), pool=1500, cold=True, gen_workers=14,
                  engines=('postgres', 'duckdb', 'clickhouse', 'irdb', 'ramsql')),
    'writes': dict(title='8 readers while 2 clients keep updating sales and customers', sales_rows=1_000_000,
                   clients=(8,), pool=20000, writers=2, engines=('postgres', 'ramsql'),
                   not_applicable={'irdb': 'IRDB does not support changing data',
                                   'irdb-nocache': 'IRDB does not support changing data',
                                   'duckdb': 'DuckDB is embedded: one process owns the database file, and the '
                                             'writers run in a second dbMeter process',
                                   'clickhouse': 'ClickHouse has no transactional row UPDATE (updates are '
                                                 'asynchronous mutations)'}),
}
RAMSQL_RESULT_ROWS = 32_768   # the largest full-result check at 4M rows: c04_having_band, 17,777 rows
COLD_SECONDS = dict(smoke=5, qualification=20)
WRITE_SQL = ('UPDATE sales SET quantity = quantity WHERE id = :{i:long};\n'
             'UPDATE customers SET signup_year = signup_year WHERE id = :{c:int}\n')
PROFILES = {'smoke': dict(trials=1, ramp=1, warmup=2, duration=3),
            'qualification': dict(trials=3, ramp=5, warmup=15, duration=60)}
MIN_RATIO = 2.0
DUCKDB_JAR = 'drivers/' + bi.VERSIONS['duckdb']['jdbc']['url'].rsplit('/', 1)[1]
# The driver's "all" jar leaves out slf4j-api, which its Driver class needs (no binding: logging is off).
CLICKHOUSE_JARS = ['drivers/' + spec['url'].rsplit('/', 1)[1]
                   for spec in (bi.VERSIONS['clickhouse_jdbc'], *bi.VERSIONS['clickhouse_jdbc']['requires'])]
DUCKDB_FILE = RUNTIME / 'cacheproof-duckdb/bi.duckdb'
FINGERPRINTS = ('f_sales', 'f_sales2', 'f_dims', 'f_dim_sums', 'f_days')


def connection(engine):
    if engine == 'postgres':
        return ['driver.jar=' + (ROOT / 'drivers/postgresql-42.7.4.jar').as_posix(),
                f'jdbc.url=jdbc:postgresql://127.0.0.1:{bi.PORTS["pg"]}/postgres', 'jdbc.user=postgres',
                'jdbc.password=', 'connection.init.sql=SET search_path TO bi']
    if engine == 'duckdb':
        # Read-only: every dbMeter process opens the file afresh, and none may change it.
        return ['driver.jar=' + (ROOT / DUCKDB_JAR).as_posix(), f'jdbc.url=jdbc:duckdb:{DUCKDB_FILE.as_posix()}',
                'jdbc.prop.duckdb.read_only=true']
    if engine == 'clickhouse':
        return ['driver.jar=' + ','.join((ROOT / j).as_posix() for j in CLICKHOUSE_JARS),
                f'jdbc.url=jdbc:clickhouse://127.0.0.1:{bi.PORTS["clickhouse"]}/bi', 'jdbc.user=default',
                'jdbc.password=']
    if engine.startswith('irdb'):
        jars = ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar')
        return ['driver.jar=' + ','.join((ROOT / j).as_posix() for j in jars),
                f'jdbc.url=jdbc:irdb://127.0.0.1:{bi.PORTS["irdb"]}/bi', 'jdbc.user=default',
                'jdbc.password=${env:IRDB_PASSWORD:-!TopSecret}']
    return ['driver.jar=' + (ROOT / 'drivers/postgresql-42.7.4.jar').as_posix(),
            f'jdbc.url=jdbc:postgresql://127.0.0.1:{bi.PORTS["ramsql"]}/ramsql', 'jdbc.user=postgres',
            'jdbc.password=', 'jdbc.prop.sslmode=disable']


COMMON_INPUTS = ('ci/cacheproof.py', 'ci/cacheproof_benchmark.py', 'ci/bi_benchmark.py', 'ci/evidence.py',
                 'examples/bi/gen.py', 'examples/bi/load.ps1', 'examples/bi/sql/f_*.sql', 'build.sh',
                 'src/**/*.java')


def files_digest(patterns):
    digest = hashlib.sha256()
    for pattern in patterns:
        for path in sorted(p for p in ROOT.glob(pattern) if p.is_file()):
            digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0')
            digest.update(path.read_bytes().replace(b'\r\n', b'\n') + b'\0')
    return digest.hexdigest()


def memory_class():
    """Memory as the nearest power of two in GB: a 16 GB VM reports 15.4-15.8 GB, which plain rounding splits."""
    gb = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30
    return 2 ** round(math.log2(gb))


def irdb_cache(engine):
    """Whether this IRDB entry runs with its subquery cache: the pinned setting, and never for irdb-nocache."""
    return engine == 'irdb' and bi.VERSIONS['irdb'].get('subquery_cache', True)


def engine_key(engine, settings):
    """Hash of everything that can change one engine's cache-proof result.

    The engine (its pinned version or exact binary) and driver, the harness, data generator and dbMeter code, the
    workload settings, and the runner class with its CPU count and memory. While the key is unchanged, the stored
    result is reused instead of measuring the engine again."""
    v = bi.VERSIONS
    specific = dict(postgres=lambda: dict(image=v['postgres_image'], jdbc=v['postgres_jdbc'],
                                          settings=bi.pg_settings(), indexes=bi.PG_INDEXES),
                    duckdb=lambda: dict(duckdb=v['duckdb']),
                    clickhouse=lambda: dict(image=v['clickhouse_image'], jdbc=v['clickhouse_jdbc'],
                                            ddl=bi.clickhouse_ddl()),
                    irdb=lambda: dict(server=v['irdb'], jdbc=v['irdb_jdbc_sha256'], fastutil=v['fastutil'],
                                      adapter=files_digest(('irdb-jdbc/**/*',)), subquery_cache=irdb_cache(engine)),
                    ramsql=lambda: dict(binary=cacheproof_digest(bi.ramsql_binary()), pin=v['ramsql'],
                                        jdbc=v['postgres_jdbc']))
    specific['irdb-nocache'] = specific['irdb']
    parts = dict(engine=engine, specific=specific[engine](), harness=files_digest(COMMON_INPUTS), settings=settings,
                 runner=dict(label=os.environ.get('RUNNER_CLASS', 'local'), cpus=os.cpu_count(),
                             memory_gb=memory_class()))
    text = json.dumps(parts, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(text.encode()).hexdigest(), parts


def cacheproof_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def available_gb():
    info = dict(line.split(':', 1) for line in Path('/proc/meminfo').read_text().splitlines())
    return int(info['MemAvailable'].split()[0]) / 2**20, int(info['MemTotal'].split()[0]) / 2**20


def used_gb():
    """Memory in use on the machine, page cache that can be dropped excluded (MemTotal - MemAvailable)."""
    available, total = available_gb()
    return total - available


def rss_gb(pid, field='VmRSS'):
    try:
        status = Path(f'/proc/{pid}/status').read_text()
    except OSError:
        return 0.0
    for line in status.splitlines():
        if line.startswith(field + ':'):
            return int(line.split()[1]) / 2**20
    return 0.0


def dbmeter_pids():
    """dbMeter client JVMs: with DuckDB, the engine runs inside them."""
    pids = []
    for proc in Path('/proc').iterdir():
        if proc.name.isdigit():
            try:
                if b'dbmeter.jar' in (proc / 'cmdline').read_bytes():
                    pids.append(int(proc.name))
            except OSError:
                pass
    return pids


class MemoryWatch:
    """Peaks, sampled every 0.5 s: machine memory in use, the server process (RAMSQL) and the dbMeter JVMs."""

    def __init__(self, server_pid=None):
        import threading
        self.server_pid, self.stop_event = server_pid, threading.Event()
        self.peak = dict(used_gb=0.0, server_rss_gb=0.0, client_rss_gb=0.0)
        self.thread = threading.Thread(target=self._sample, daemon=True)

    def _sample(self):
        while not self.stop_event.is_set():
            sample = dict(used_gb=used_gb(), client_rss_gb=sum(rss_gb(p) for p in dbmeter_pids()),
                          server_rss_gb=rss_gb(self.server_pid) if self.server_pid else 0.0)
            for k, v in sample.items():
                self.peak[k] = max(self.peak[k], v)
            self.stop_event.wait(.5)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop_event.set()
        self.thread.join()
        if self.server_pid:   # the server's own high-water mark covers loading too
            self.peak['server_peak_rss_gb'] = rss_gb(self.server_pid, 'VmHWM')


IDLE = {}   # machine memory in use just before each engine started, set by the phases


GEN_PY_ROWS = 4_000_000   # the largest data the CI suites ran gen.py for, before the oracle wrote larger data


def release_memory(seconds=120):
    """Before RAMSQL starts: what still holds memory, then stop what the earlier engines left behind.

    RAMSQL sizes its server to the memory available when it starts. In one run only 3.9 of 15.6 GB were available
    after IRDB (14.7 GB in another suite), and RAMSQL could not start. The processes are logged first, so the cause
    shows in the job log."""
    available, total = available_gb()
    bi.log(f'memory before RAMSQL: {available:.1f} of {total:.1f} GB available')
    for argv in (['ps', '-eo', 'rss,pid,ppid,comm,args', '--sort=-rss'], ['docker', 'ps', '-a']):
        listing = subprocess.run(argv, capture_output=True, text=True).stdout.splitlines()
        bi.log('\n'.join(line[:200] for line in listing[:9]))
    if available >= 0.7 * total:
        return
    for container in (bi.PG_CONTAINER, bi.CH_CONTAINER):
        subprocess.run(['docker', 'rm', '-f', container], capture_output=True)
    for pattern in ('irdbServerConsole', 'dbmeter.irdb.CopyToIrdb', 'build/dbmeter.jar'):
        subprocess.run(['pkill', '-f', pattern], capture_output=True)
    subprocess.run(['sudo', '-n', 'sh', '-c', 'sync; echo 3 > /proc/sys/vm/drop_caches'], capture_output=True)
    deadline = time.monotonic() + seconds
    while available_gb()[0] < 0.7 * total and time.monotonic() < deadline:
        time.sleep(5)
    bi.log(f'memory after releasing: {available_gb()[0]:.1f} of {total:.1f} GB available')


def write_configs(workload, expected_dir, slices, sales_rows=None):
    """<engine>.properties (data fingerprints + workload checks) and <engine>-load-<slice>.properties."""
    checks = []
    for name in FINGERPRINTS:
        checks += [f'check.{name}.file=' + (ROOT / f'examples/bi/sql/{name}.sql').as_posix(),
                   f'check.{name}.expect.csv=' + (expected_dir / f'{name}.csv').as_posix()]
    for engine in ENGINES:
        base = ['include=checks.properties', *connection(engine), f'run.databaseLabel={LABELS[engine]}',
                'load.queryTimeout=300s', 'load.reportInterval=15s', *checks]
        (workload / f'{engine}.properties').write_text('\n'.join(base) + '\n')
        for s in range(slices):
            lines = [f'include={engine}.properties']
            for t in cacheproof.TEMPLATES:
                p = f'scenario.{t.name}'
                lines += [f'{p}.file=sql/{t.name}.sql', f'{p}.params.file=params/{t.name}-{s}.csv',
                          f'{p}.params.mode=sequential', f'{p}.expect.csv=expected/ok.csv']
            (workload / f'{engine}-load-{s}.properties').write_text('\n'.join(lines) + '\n')
        (workload / f'{engine}-writes.properties').write_text('\n'.join([
            f'include={engine}.properties', 'scenario.w_touch.file=sql/w_touch.sql',
            'scenario.w_touch.params.file=params/writes.csv', 'scenario.w_touch.params.mode=random']) + '\n')
    if sales_rows:
        (workload / 'sql/w_touch.sql').write_text(WRITE_SQL)
        rng = random.Random(7)
        cacheproof.write_csv(workload / 'params/writes.csv', ['i', 'c'],
                             [[rng.randint(1, sales_rows), rng.randint(1, cacheproof.N_CUSTOMERS)] for _ in range(100_000)])


def dbmeter_load(engine, config, out, name, threads, ramp, warmup, duration, env):
    java = ['java', '-Duser.timezone=UTC', '-jar', ROOT / 'build/dbmeter.jar']
    return bi.run(java + ['load', '--skip-setup', '-c', config, '--set', f'load.threads={threads}',
                          '--set', f'load.rampUp={ramp}s', '--set', f'load.warmup={warmup}s',
                          '--set', f'load.duration={duration}s', '--set', 'run.tag.variant=cacheproof',
                          '--run-id', f'cacheproof-{engine}-{name}', '--node', 'local', '--out', out / name],
                  out / f'{name}.txt', check=False, env=env)


def run_engine(engine, workload, profile, clients, env, pool, cold_slice=None, writers=0, server_pid=None):
    """Checks, then every trial and client count on its own parameter slice. Returns the engine's record, with
    each run's numbers already read so that the record stands on its own when it is stored and reused."""
    loaded = used_gb()
    with MemoryWatch(server_pid) as watch:
        record = _run_engine(engine, workload, profile, clients, env, pool, cold_slice, writers)
    idle = IDLE.get(engine)
    record['memory'] = dict(idle_used_gb=idle, loaded_used_gb=loaded, **watch.peak,
                            held_after_load_gb=None if idle is None else loaded - idle,
                            peak_over_idle_gb=None if idle is None else watch.peak['used_gb'] - idle)
    if engine == 'duckdb' and DUCKDB_FILE.exists():
        record['memory']['database_file_gb'] = DUCKDB_FILE.stat().st_size / 2**30
    bi.log(f'{LABELS[engine]} memory: ' + json.dumps({k: round(v, 2) if isinstance(v, float) else v
                                                    for k, v in record['memory'].items()}))
    return record


def _run_engine(engine, workload, profile, clients, env, pool, cold_slice=None, writers=0):
    out = OUT / engine
    out.mkdir(parents=True, exist_ok=True)
    java = ['java', '-Duser.timezone=UTC', '-jar', ROOT / 'build/dbmeter.jar']
    record = dict(engine=engine, runs=[])
    if cold_slice is not None:
        # Before anything else touches the data, not even the checks: one client, no ramp-up, no warm-up.
        seconds = COLD_SECONDS[profile]
        bi.log(f'\n===== {LABELS[engine]} first {seconds} s after loading, 1 client =====')
        dbmeter_load(engine, workload / f'{engine}-load-{cold_slice}.properties', out, 'cold', 1, 0, 0, seconds, env)
        report = out / 'cold' / 'local.json'
        run = dict(report=str(report.relative_to(OUT)) if report.exists() else None)
        if run['report']:
            run['result'] = read_run(run, dict(ramp=0, warmup=0, duration=seconds), pool)
        record['cold'] = run
    code = bi.run(java + ['check', '--skip-setup', '-c', workload / f'{engine}.properties', '--junit', out / 'checks.xml'],
                  out / 'checks.txt', check=False, env=env)
    record['checks_passed'] = code == 0
    if code:
        bi.annotate('warning', f'{LABELS[engine]} checks', 'some cache-proof checks failed; see checks.txt')
    policy = PROFILES[profile]
    for trial in range(policy['trials']):
        for c, n in enumerate(clients):
            slice_ = trial * len(clients) + c
            name = f'trial{trial + 1}-{n}'
            bi.log(f'\n===== {LABELS[engine]} cache-proof mix, trial {trial + 1}, {n} client(s), slice {slice_} =====')
            writer = None
            if writers:   # same ramp-up, warm-up and duration as the readers, in a second dbMeter process
                writer = subprocess.Popen(
                    java + ['load', '--skip-setup', '-c', workload / f'{engine}-writes.properties',
                            '--set', f'load.threads={writers}', '--set', f'load.rampUp={policy["ramp"]}s',
                            '--set', f'load.warmup={policy["warmup"]}s', '--set', f'load.duration={policy["duration"]}s',
                            '--run-id', f'cacheproof-{engine}-{name}-writes', '--node', 'local',
                            '--out', out / f'{name}-writes'],
                    stdout=open(out / f'{name}-writes.txt', 'w'), stderr=subprocess.STDOUT, env=dict(os.environ, **env))
            dbmeter_load(engine, workload / f'{engine}-load-{slice_}.properties', out, name, n, policy['ramp'],
                         policy['warmup'], policy['duration'], env)
            report = out / name / 'local.json'
            run = dict(trial=trial + 1, clients=n, slice=slice_,
                       report=str(report.relative_to(OUT)) if report.exists() else None)
            if run['report']:
                run['result'] = read_run(run, policy, pool)
            if writer:
                writer.wait()
                run['writes'] = read_writes(out / f'{name}-writes' / 'local.json')
            record['runs'].append(run)
    return record


def read_writes(report):
    """Writer throughput and failures; None if the writer produced no report."""
    if not report.exists():
        return None
    data = json.loads(report.read_text())
    window = (data['measuredEnd'] - data['measuredStart']) / 1000
    s = data['scenarios'].get('w_touch', {})
    count = s.get('latencyMicros', {}).get('count', 0)
    return dict(tps=count / window if window else 0, count=count, errors=s.get('errors', 0),
                p99_ms=bi_percentile([s], 99) / 1000 if count else 0.0)


def read_run(run, policy, pool):
    """Totals and per-template numbers of one dbMeter report, with the pool-exhaustion check."""
    data = json.loads((OUT / run['report']).read_text())
    window = (data['measuredEnd'] - data['measuredStart']) / 1000
    scenarios = {name: s for name, s in data['scenarios'].items() if name != 'TOTAL'}
    # Executions outside the measured window (ramp-up, warm-up) also advance the parameter cursor. Bound them by
    # the measured rate over the whole run, with 10% headroom for the busiest second.
    span = (policy['ramp'] + policy['warmup'] + policy['duration']) / policy['duration'] * 1.1
    used = {name: s['latencyMicros']['count'] * span for name, s in scenarios.items()}
    count = sum(s['latencyMicros']['count'] for s in scenarios.values())
    return dict(qps=count / window, count=count,
                errors=sum(s['errors'] for s in scenarios.values()), wrong=sum(s['wrong'] for s in scenarios.values()),
                verified=sum(s.get('verified', 0) for s in scenarios.values()),
                p99_ms=bi_percentile(scenarios.values(), 99) / 1000,
                exhausted=sorted(n for n, u in used.items() if u > pool),
                templates={n: dict(qps=s['latencyMicros']['count'] / window,
                                   p50_ms=bi_percentile([s], 50) / 1000) for n, s in scenarios.items()},
                missing=sorted({t.name for t in cacheproof.TEMPLATES} - set(scenarios)))


def bi_percentile(stats, pct):
    """Percentile in microseconds of merged dbMeter latency histograms (evidence.percentile's convention)."""
    stats = [s['latencyMicros'] for s in stats if s['latencyMicros']['count']]
    return float(percentile(stats, pct)) if stats else 0.0


def summarize(records, profile, clients, pool, meta):
    policy = PROFILES[profile]
    issues, rows, notes = [], [], []
    per = {}
    engine_issues = {}
    capacity = {}
    for engine, record in records.items():
        start, noted = len(issues), len(notes)
        engine_issues[engine] = issues  # replaced below by this engine's own slice
        # A reference's own errors and wrong answers are noted, not held against RAMSQL (owner's rule): its timings
        # still count, which can only favour the reference. Missing evidence and RAMSQL's own answers still fail.
        flagged = issues if engine == 'ramsql' else notes
        if meta.get('capacity_suite'):
            # Whether each engine can hold this data on this machine is the measurement: an engine that cannot start,
            # load or finish is recorded with its reason. RAMSQL's wrong answers still invalidate.
            capacity[engine] = dict(ran=not record.get('error'), reason=record.get('error'))
            if record.get('error'):
                engine_issues[engine] = []
                continue
        if record.get('error'):
            flagged.append(f"{LABELS[engine]}: {record['error']}")
        if not record.get('checks_passed'):
            flagged.append(f'{LABELS[engine]}: cache-proof correctness checks failed (see {engine}/checks.txt)')
        for run in record.get('runs', []):
            key = (engine, run['clients'])
            if 'result' not in run and not run.get('report'):
                issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: no report")
                continue
            r = run['result'] if 'result' in run else read_run(run, policy, pool)
            per.setdefault(key, []).append(r)
            for kind in ('errors', 'wrong'):
                if r[kind]:
                    flagged.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: {r[kind]} {kind}")
            if r['exhausted']:
                issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: parameter pool of "
                              f"{pool:,} may have wrapped for {', '.join(r['exhausted'])}; rerun with a larger --pool")
            if r['missing']:
                flagged.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: no successful "
                               f"execution of {', '.join(r['missing'])}")
        cold = record.get('cold')
        if meta.get('cold_start') and not record.get('error'):
            if not cold or 'result' not in cold:
                issues.append(f'{LABELS[engine]}: no report for the first seconds after loading')
            elif cold['result']['errors'] or cold['result']['wrong']:
                flagged.append(f"{LABELS[engine]} first seconds after loading: {cold['result']['errors']} errors, "
                               f"{cold['result']['wrong']} wrong")
        if meta.get('writers') and not record.get('error'):
            for run in record.get('runs', []):
                w = run.get('writes')
                if not w or not w['count']:
                    issues.append(f"{LABELS[engine]} trial {run['trial']}: the writers completed no update")
                elif w['errors']:
                    flagged.append(f"{LABELS[engine]} trial {run['trial']}: {w['errors']} failed updates")
        if len([run for run in record.get('runs', []) if 'result' in run or run.get('report')]) != policy['trials'] * len(clients):
            issues.append(f'{LABELS[engine]}: not every trial and client count produced a report')
        # Noted reference trials are not stored for reuse: a later run measures that engine again.
        engine_issues[engine] = issues[start:] + notes[noted:]
    for n in clients:
        row = dict(clients=n, engines={})
        for engine in ENGINES:
            trials = per.get((engine, n), [])
            if len(trials) == policy['trials']:
                row['engines'][engine] = dict(
                    median_qps=statistics.median(t['qps'] for t in trials), min_qps=min(t['qps'] for t in trials),
                    max_qps=max(t['qps'] for t in trials), median_p99_ms=statistics.median(t['p99_ms'] for t in trials),
                    wrong=sum(t['wrong'] for t in trials), errors=sum(t['errors'] for t in trials),
                    verified=sum(t['verified'] for t in trials),
                    templates={name: statistics.median(t['templates'].get(name, {}).get('qps', 0) for t in trials)
                               for name in (x.name for x in cacheproof.TEMPLATES)})
                writes = [run['writes'] for run in records[engine].get('runs', [])
                          if run['clients'] == n and run.get('writes')]
                if writes:
                    row['engines'][engine]['writes_tps'] = statistics.median(w['tps'] for w in writes)
                    row['engines'][engine]['writes_p99_ms'] = statistics.median(w['p99_ms'] for w in writes)
        e = row['engines']
        expected = [r for r in REFERENCES if r not in meta.get('not_applicable', {})]
        refs = [e[r]['median_qps'] for r in expected if r in e]
        if 'ramsql' in e and refs:
            row['ratio_to_fastest'] = e['ramsql']['median_qps'] / max(refs)
            row['advantage'] = (row['ratio_to_fastest'] >= MIN_RATIO and len(refs) == len(expected) and
                                e['ramsql']['min_qps'] > max(e[r]['max_qps'] for r in expected if r in e))
        rows.append(row)
    valid = not issues
    sources = {engine: record.get('reused_from') for engine, record in records.items()}
    cold = {engine: record['cold']['result'] for engine, record in records.items()
            if (record.get('cold') or {}).get('result')}
    memory = {engine: record['memory'] for engine, record in records.items() if record.get('memory')}
    if meta.get('capacity_suite') and not any(c['ran'] for c in capacity.values()):
        valid = False
        issues.append('no engine ran: the machine, not the engines, is the likely cause')
    return dict(schema=1, profile=profile, policy=policy, pool=pool, clients=clients, valid=valid, issues=issues,
                reference_notes=notes,
                engine_issues=engine_issues, sources=sources, cold=cold, memory=memory, capacity=capacity,
                rows=rows, templates=[t.name for t in cacheproof.TEMPLATES], **meta)


SHOWN = ('ramsql', 'postgres', 'duckdb', 'clickhouse', 'irdb', 'irdb-nocache')
SHORT = {'ramsql': 'RAMSQL', 'postgres': 'PG', 'duckdb': 'DuckDB', 'clickhouse': 'CH', 'irdb': 'IRDB',
         'irdb-nocache': 'IRDB no cache'}


def capacity_reason(reason):
    """The part of an engine's failure that says why, on one line: RAMSQL's own startup refusal ("startup needs N GiB
    ... grants M GiB") when there is one, else the end of the error."""
    text = ' '.join((reason or '').replace('%0A', ' ').split())
    start = text.find('startup needs')
    text = text[start:].split(' Lower --table-rows')[0][:200] if start >= 0 else text[-300:]
    return text.replace('|', '/')


def reference_names(summary):
    names = [LABELS[r] for r in REFERENCES if r not in summary.get('not_applicable', {})]
    return ' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1]


def markdown(summary):
    shown = [x for x in SHOWN if x not in summary.get('not_applicable', {})]
    lines = [f"# Cache-proof comparison: {summary.get('suite_title', 'a new, verified answer for every execution')}", '',
             ('**Valid evidence.**' if summary['valid'] else '**INVALID OR INCOMPLETE — see the issues below.**'), '',
             f"{summary['sales_rows']:,} sales rows{' (skewed)' if summary.get('skew') else ''}; {len(summary['templates'])} query templates picked at random per "
             f"execution; {summary['policy']['trials']} trial(s) of {summary['policy']['duration']} s measured per client "
             f"count; RAMSQL {summary.get('ramsql_storage', '?')} storage; {summary['pool']:,} distinct parameter rows per template and run, never reused against the same "
             'server process. Every execution was checked against an independently computed fingerprint.', '',
             '| Clients | ' + ' | '.join(f'{LABELS[x]} q/s' for x in shown) +
             ' | RAMSQL / fastest reference | p99 ms (' + ' · '.join(SHORT[x] for x in shown) + ') |',
             '| ---: ' * (len(shown) + 3) + '|']
    for row in summary['rows']:
        e = row['engines']
        cell = lambda engine: f"{e[engine]['median_qps']:,.1f}" if engine in e else 'not scored'
        p99 = ' · '.join(f"{e[x]['median_p99_ms']:.1f}" if x in e else '-' for x in shown)
        ratio = row.get('ratio_to_fastest')
        ratio = '-' if ratio is None else (f'**{ratio:.2f}×**' if ratio >= MIN_RATIO else f'{ratio:.2f}×')
        lines.append(f"| {row['clients']} | " + ' | '.join(cell(x) for x in shown) + f' | {ratio} | {p99} |')
    last = summary['rows'][-1] if summary['rows'] else None
    if last and last['engines']:
        lines += ['', f"### Per template, {last['clients']} clients (median q/s)", '',
                  '| Template | ' + ' | '.join(LABELS[x] for x in shown) + ' |', '| --- ' + '| ---: ' * len(shown) + '|']
        for name in summary['templates']:
            cells = [f"{last['engines'][x]['templates'][name]:,.1f}" if x in last['engines'] else '-'
                     for x in shown]
            lines.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    writes = [(row['clients'], x, row['engines'][x]) for row in summary['rows'] for x in shown
              if 'writes_tps' in row['engines'].get(x, {})]
    if writes:
        lines += ['', f"### Writes during the reads ({summary.get('writers')} writer clients)", '',
                  '| Readers | Engine | Updates/s (2 statements each) | Update p99 ms |', '| ---: | --- | ---: | ---: |']
        lines += [f"| {n} | {LABELS[x]} | {e['writes_tps']:,.1f} | {e['writes_p99_ms']:.1f} |" for n, x, e in writes]
    if summary.get('cold'):
        lines += ['', '### First seconds after loading (1 client, nothing warmed up, before the checks)', '',
                  '| Engine | q/s | p99 ms |', '| --- | ---: | ---: |']
        lines += [f"| {LABELS[x]} | {c['qps']:,.1f} | {c['p99_ms']:.1f} |" for x, c in summary['cold'].items()]
    for engine, reason in summary.get('not_applicable', {}).items():
        lines += ['', f'{LABELS[engine]}: not run. {reason}.']
    capacity = {e: c for e, c in summary.get('capacity', {}).items() if e in shown}
    if capacity:
        mem = summary.get('memory', {})
        lines += ['', f"### Capacity: {summary['sales_rows']:,} sales rows on this machine "
                      f"({summary.get('machine', {}).get('memory_gb', '?')} GB, {summary.get('machine', {}).get('cpus', '?')} CPUs)", '',
                  '| Engine | Held the data and answered | Peak memory over idle (GB) | Why not |', '| --- | --- | ---: | --- |']
        for e, c in capacity.items():
            peak = (mem.get(e) or {}).get('peak_over_idle_gb')
            why = capacity_reason(c['reason']) if not c['ran'] else ''
            lines.append(f"| {LABELS[e]} | {'yes' if c['ran'] else '**no**'} | "
                         f"{'-' if peak is None else f'{peak:.1f}'} | {why} |")
    memory = {e: m for e, m in summary.get('memory', {}).items() if e in shown}
    if memory:
        gb = lambda v: '-' if v is None else f'{v:.1f}'
        lines += ['', '### Memory (GB)', '',
                  'Machine memory in use (MemTotal − MemAvailable) before the engine started, held once its data was '
                  'loaded, and at the peak of the checks and timed runs; the client column is the dbMeter JVMs, '
                  'in which DuckDB runs.', '',
                  '| Engine | Held after loading | Peak over idle | Server process peak RSS | dbMeter JVMs peak RSS | '
                  'Database file |', '| --- | ---: | ---: | ---: | ---: | ---: |']
        for e, m in memory.items():
            lines.append(f"| {LABELS[e]} | {gb(m.get('held_after_load_gb'))} | {gb(m.get('peak_over_idle_gb'))} | "
                         f"{gb(m.get('server_peak_rss_gb'))} | {gb(m.get('client_rss_gb'))} | "
                         f"{gb(m.get('database_file_gb'))} |")
    setups = [f"- {LABELS[e]}: {text}." for e, text in summary.get('setups', {}).items() if e in shown]
    if setups:
        lines += ['', 'Engine setups:', ''] + setups
    refs = reference_names(summary)
    note = f'Ratios are against {refs}' if ' and ' not in refs else f'Ratios are against the fastest of {refs}'
    if 'irdb' in shown:
        note += (', IRDB as the reviewers configured it (subquery cache on); IRDB without its subquery cache is shown '
                 'for comparison only')
    lines += ['', note + ". Bold marks at least 2×. Each template's SQL is in ci/cacheproof.py.", '']
    reused = {e: s for e, s in summary.get('sources', {}).items() if s}
    if reused:
        lines += ['Reused results (nothing that affects them changed since; key = hash of the engine, its driver, the '
                  'harness, the data and the runner). Results from different runs come from different VMs of the same '
                  'runner type:', '']
        lines += [f"- {LABELS[e]}: {s['run_url']} (key {s['key'][:12]})" for e, s in reused.items()] + ['']
    if summary['issues']:
        lines += ['Issues:', ''] + ['- ' + i for i in summary['issues']] + ['']
    if summary.get('reference_notes'):
        lines += ['Reference engines\' own errors and wrong answers (noted; they do not invalidate the evidence, and '
                  'their timings still count):', ''] + ['- ' + i for i in summary['reference_notes']] + ['']
    return '\n'.join(lines) + '\n'


def store(results, summary, records, keys, measured, meta):
    """Keep each newly measured engine whose evidence is clean under its key, plus the latest comparison."""
    for engine in measured:
        if summary['engine_issues'].get(engine) or engine not in records:
            bi.log(f'{LABELS[engine]}: not stored, its evidence has issues')
            continue
        key, parts = keys[engine]
        target = results / 'cacheproof' / engine / f'{key}.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        record = dict(records[engine], key=key, key_parts=parts, run_url=meta['run_url'],
                      recorded=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        for run in record.get('runs', []) + [record.get('cold') or {}]:
            run.pop('report', None)   # raw reports stay in the run's artifact
        target.write_text(json.dumps(record, indent=2) + '\n')
    latest = results / 'cacheproof/latest'
    latest.mkdir(parents=True, exist_ok=True)
    for old in ('latest.json', 'latest.md'):   # before suites, the mix wrote here
        (results / 'cacheproof' / old).unlink(missing_ok=True)
    (latest / f"{summary['suite']}.json").write_text(json.dumps(summary, indent=2) + '\n')
    (latest / f"{summary['suite']}.md").write_text(markdown(summary))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--suite', choices=SUITES, default='mix')
    ap.add_argument('--sales-rows', type=int, help="default: the suite's")
    ap.add_argument('--profile', choices=PROFILES, default='qualification')
    ap.add_argument('--clients', help="comma-separated; default: the suite's")
    ap.add_argument('--pool', type=int, help="parameter rows per template and timed run; default: the suite's")
    ap.add_argument('--engines', help="comma-separated; default: every engine the suite applies to")
    ap.add_argument('--results', type=Path, help='checkout of the results branch: reuse and store per-engine results')
    ap.add_argument('--rerun', action='store_true', help='measure every engine even if a stored result matches')
    a = ap.parse_args()
    suite = SUITES[a.suite]
    a.sales_rows = a.sales_rows or suite['sales_rows']
    a.pool = a.pool or suite['pool']
    clients = [int(c) for c in a.clients.split(',')] if a.clients else list(suite['clients'])
    not_applicable = suite.get('not_applicable', {})
    engines = [e for e in (a.engines.split(',') if a.engines else suite.get('engines', ENGINES)) if e]
    if set(engines) & set(not_applicable):
        ap.error(f'{a.suite}: ' + '; '.join(f'{e}: {not_applicable[e]}' for e in set(engines) & set(not_applicable)))
    skew, writers, cold = suite.get('skew', False), suite.get('writers', 0), suite.get('cold', False)
    slices = PROFILES[a.profile]['trials'] * len(clients)
    cold_slice = slices if cold else None
    global OUT
    OUT = ROOT / 'reports/cacheproof' / a.suite
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)

    gen_root = RUNTIME / 'cacheproof-gen'
    workload = RUNTIME / 'cacheproof-workload'
    t0 = time.monotonic()
    ready, generator = [], None

    def start_generators():
        # The BI generator writes expected results next to itself, so run a copy: the checkout stays untouched.
        nonlocal generator
        shutil.rmtree(gen_root, ignore_errors=True)
        (gen_root / 'examples/bi').mkdir(parents=True)
        shutil.copy(ROOT / 'examples/bi/gen.py', gen_root / 'examples/bi/gen.py')
        bi.DATA = gen_root / 'build/bi'
        # gen.py holds every sales row in Python lists (~180 bytes a row): above GEN_PY_ROWS it writes the dimension
        # tables and the first GEN_PY_ROWS sales rows only, and the oracle, whose rows are the same functions of the id,
        # streams all sales files. Its fingerprint of those first rows must equal the oracle's.
        gen_rows = min(a.sales_rows, GEN_PY_ROWS)
        bi.run([sys.executable, '-I', gen_root / 'examples/bi/gen.py', str(gen_rows)], OUT / 'generator.log')
        expected = gen_root / 'examples/bi/expected'
        if gen_rows < a.sales_rows or skew:
            theirs = [int(v) for name in ('f_sales', 'f_sales2')
                      for v in (expected / f'{name}.csv').read_text().splitlines()[1].split(',')]
            if cacheproof.Data(a.sales_rows).fingerprint(gen_rows) != theirs:
                raise RuntimeError('the numpy oracle does not reproduce the generator data')
            # Skewed: the same rows, reassigned to hot customers and stores, before any engine loads them.
            cacheproof.write_sales(cacheproof.Data(a.sales_rows, skew=skew), bi.DATA, expected)
            bi.log(f'{a.sales_rows:,} sales rows written by the oracle' + (' (skewed)' if skew else '')
                   + f'; gen.py data matches its first {gen_rows:,} rows')
        shutil.rmtree(workload, ignore_errors=True)
        generator = subprocess.Popen([sys.executable, ROOT / 'ci/cacheproof.py', workload, '--sales-rows',
                                      str(a.sales_rows), '--slices', str(slices + (1 if cold else 0)),
                                      '--pool', str(a.pool)] + (['--skew'] if skew else []) +
                                     (['--workers', str(suite['gen_workers'])] if 'gen_workers' in suite else []),
                                     stdout=open(OUT / 'workload.log', 'w'), stderr=subprocess.STDOUT)

    def workload_ready():
        if generator.wait():
            raise RuntimeError('workload generation failed; see workload.log')
        if not ready:
            expected = gen_root / 'examples/bi/expected'
            ours = json.loads((workload / 'data-fingerprint.json').read_text())
            theirs = [int(v) for name in ('f_sales', 'f_sales2')
                      for v in (expected / f'{name}.csv').read_text().splitlines()[1].split(',')]
            if ours != theirs:
                raise RuntimeError('the numpy oracle does not reproduce the generator data')
            write_configs(workload, expected, slices + (1 if cold else 0), a.sales_rows)
            bi.log(f'workload ready after {time.monotonic() - t0:.0f} s')
            ready.append(True)

    version = subprocess.check_output([bi.ramsql_binary(), '--version'], text=True).split()[-1]
    source = bi.VERSIONS['ramsql']
    meta = dict(suite=a.suite, suite_title=suite['title'], skew=skew, writers=writers, cold_start=cold,
                not_applicable=not_applicable, sales_rows=a.sales_rows, ramsql_version=version,
                irdb_subquery_cache=irdb_cache('irdb'), postgres_image=bi.PG_IMAGE, host=bi.host_info(),
                postgres_settings=bi.pg_settings(), postgres_indexes=bi.PG_INDEXES, clickhouse_image=bi.CH_IMAGE,
                duckdb_version=bi.VERSIONS['duckdb']['python'], setups=SETUPS, capacity_suite=suite.get('capacity', False),
                machine=dict(memory_gb=round(available_gb()[1], 1), cpus=len(os.sched_getaffinity(0))),
                run_url=f"{os.environ.get('GITHUB_SERVER_URL', '')}/{os.environ.get('GITHUB_REPOSITORY', '')}"
                        f"/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}")
    records = {}
    work = RUNTIME / 'cacheproof-irdb'
    settings = dict(suite=a.suite, sales_rows=a.sales_rows, profile=a.profile, clients=clients, pool=a.pool,
                    skew=skew, writers=writers, cold=cold)
    keys, cached = {}, {}
    for engine in engines:
        keys[engine] = engine_key(engine, settings)
        stored = a.results / 'cacheproof' / engine / f'{keys[engine][0]}.json' if a.results else None
        if stored and stored.exists() and not a.rerun:
            record = json.loads(stored.read_text())
            record['reused_from'] = dict(run_url=record.get('run_url'), key=keys[engine][0])
            cached[engine] = record
            bi.log(f'{LABELS[engine]}: nothing changed since {record.get("run_url")}; reusing its result')
    to_run = [engine for engine in engines if engine not in cached]

    def phase(engine, body):
        bi.log(f'\n########## {LABELS[engine]} ##########')
        try:
            records[engine] = body()
        except Exception as error:   # report it and go on with the other engines
            records[engine] = dict(engine=engine, error=''.join(traceback.format_exception_only(error)).strip()[-1500:])
            bi.annotate('error', f'{LABELS[engine]} failed', records[engine]['error'])
            traceback.print_exc()

    profile, env = a.profile, {}

    # Each phase waits for the workload generator (its scratch memory and page cache) before it notes the idle memory
    # and starts its engine, so the memory an engine holds is measured without the generator's.
    def idle(engine):
        workload_ready()
        IDLE[engine] = used_gb()

    def pg_phase():
        idle('postgres')
        with bi.postgres(OUT):
            bi.load_pg()
            if 'postgres' in to_run:
                return run_engine('postgres', workload, profile, clients, env, a.pool, cold_slice, writers)

    def irdb_phase(engine):
        shutil.rmtree(work, ignore_errors=True)   # a fresh data directory for each configuration
        idle(engine)
        with bi.irdb(work, OUT, nocache=not irdb_cache(engine)):
            with bi.postgres_again(OUT):   # source for CopyToIrdb only, stopped before timing
                bi.load_irdb()
            return run_engine(engine, workload, profile, clients, env, a.pool, cold_slice)

    def duckdb_phase():
        idle('duckdb')
        bi.load_duckdb(DUCKDB_FILE)
        return run_engine('duckdb', workload, profile, clients, env, a.pool, cold_slice)

    def clickhouse_phase():
        idle('clickhouse')
        with bi.clickhouse(OUT):
            bi.load_clickhouse()
            return run_engine('clickhouse', workload, profile, clients, env, a.pool, cold_slice)

    def ramsql_phase():
        # Decide the storage now, not at start-up: an hour of PostgreSQL and IRDB leaves less memory free. Dense
        # rows if they fit this machine now, else compact integer banks; a start rejected for its memory budget
        # is retried once with compact banks. Every attempt is recorded.
        release_memory()
        attempts = meta['ramsql_attempts'] = []
        for storage in ('auto', 'compact'):
            args, used = bi.ramsql_args(a.sales_rows, storage, read_only=not writers)
            if source.get('reactor_cpu_locality') is True:
                # Locality pins one worker to each CPU the server may use, and RAMSQL refuses to start unless the
                # counts match (ReactorLocalityNeedsOneCpuPerWorker): on a 4-vCPU runner that is the usual 4, on
                # larger machines it lifts bi.ramsql_args' cap of 8 workers.
                args[args.index('--workers') + 1] = str(len(os.sched_getaffinity(0)))
                args.append('--reactor-cpu-locality')
            if source.get('reactor_idle_priority') is True:
                args.append('--reactor-idle-priority')
            # The full-result checks of a few templates exceed RAMSQL's default 8,192-row result limit at 4M rows
            # (the timed statements return one row). The server's own option raises it; it is in server_arguments.
            args += ['--result-rows', str(RAMSQL_RESULT_ROWS)]
            capacity = json.loads(subprocess.check_output([bi.ramsql_binary(), '--machine-capacity'] + args, text=True))
            attempts.append(dict(storage=used, args=args, capacity=capacity))
            meta.update(ramsql_args=args, ramsql_storage=used)
            bi.log(f'RAMSQL {used} storage: ' + json.dumps(attempts[-1]))
            idle('ramsql')
            try:
                with bi.server([bi.ramsql_binary()] + args, bi.PORTS['ramsql'], OUT / 'ramsql-server.log') as child:
                    bi.load_ramsql()
                    record = run_engine('ramsql', workload, profile, clients, env, a.pool, cold_slice, writers,
                                        server_pid=child.pid)
                    return dict(record, storage=used, server_arguments=args)
            except RuntimeError as error:
                attempts[-1]['error'] = str(error)[-500:]
                if used == 'compact' or 'BudgetExceeded' not in str(error):
                    raise
        # Every storage was refused for its memory budget (with table banks 'auto' and 'compact' are the same
        # typed storage): RAMSQL cannot hold this data on this machine.
        raise RuntimeError(attempts[-1].get('error', 'RAMSQL did not start'))

    if to_run:
        start_generators()
    irdbs = [engine for engine in to_run if engine.startswith('irdb')]
    if 'postgres' in to_run or irdbs:   # PostgreSQL is also IRDB's load source
        phase('postgres', pg_phase)
        if records.get('postgres') is None:
            records.pop('postgres', None)
    for engine in irdbs:
        phase(engine, lambda: irdb_phase(engine))
    subprocess.run(['docker', 'rm', '-f', bi.PG_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if 'duckdb' in to_run:
        phase('duckdb', duckdb_phase)
        DUCKDB_FILE.unlink(missing_ok=True)   # its memory and page cache go back before the next engine
    if 'clickhouse' in to_run:
        phase('clickhouse', clickhouse_phase)
    if 'ramsql' in to_run:
        phase('ramsql', ramsql_phase)
    records.update(cached)
    if records.get('ramsql') is not None:   # None: RAMSQL could not hold the data (reported as such)
        meta['ramsql_storage'] = records['ramsql'].get('storage', meta.get('ramsql_storage'))

    summary = summarize(records, profile, clients, a.pool, meta)
    if a.results:
        store(a.results, summary, records, keys, to_run, meta)
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    text = markdown(summary)
    (OUT / 'summary.md').write_text(text)
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(text)
    if not summary['valid']:
        sys.exit('cache-proof evidence is invalid or incomplete: ' + '; '.join(summary['issues'])[:2000])


if __name__ == '__main__':
    main()

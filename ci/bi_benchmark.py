"""Runs the BI suite (examples/bi) on a Linux GitHub runner the way it runs locally on Windows.

Same flow as examples/bi/run_baselines.ps1 followed by run_ramsql.ps1: one engine active at a time, the 24 data
and query checks, the cache-proof 19-query mix at each client count (every execution verified), then the read/write
invariant test. Reports land in reports/bi/<engine>/<timestamp>-cacheproof/ exactly as locally, and
results/collect.py + results/compare.py turn them into results/latest_comparison.md.

Prerequisites (see .github/workflows/bi-benchmark.yml): python ci/bootstrap.py ramsql, python ci/bootstrap.py
dependencies, sh build.sh. Engines: PostgreSQL in Docker (host network, port 5432), IRDB with .NET (port 5060),
RAMSQL from the pinned release (port 5433; results/collect.py recognises RAMSQL by that port).
"""
import argparse
import contextlib
import datetime
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parent.parent
BI = ROOT / 'examples/bi'
DATA = ROOT / 'build/bi'
RUNTIME = ROOT / '.ci-runtime'
VERSIONS = json.loads((ROOT / 'ci/versions.json').read_text())
PG_IMAGE = VERSIONS['postgres_image']
PG_CONTAINER = 'dbmeter-bi-postgres'
PORTS = dict(pg=5432, irdb=5060, ramsql=5433, clickhouse=8123)
# Same budgets as examples/bi/start_ramsql.ps1, in CREATE order; padded to the build's table slot count.
RAMSQL_TABLE_ROWS = [16, 512, 64, 4096, 131072, 1024, 2_000_000, 256]
RAMSQL_MAX_CLIENTS = 56
# --work-rows defaults to the largest table (2M rows): a 4.1 GB query workspace plus 4.4 GB per extra read worker,
# 15 GB at startup, which a 16 GB runner cannot hold. 262,144 rows keeps it at ~11 GB and every BI check passes
# (checked locally on 0.4.3). Workers as in ci/live_benchmark.py: one per CPU, at most 8.
RAMSQL_WORK_ROWS = 262144


def log(message):
    print(message, flush=True)


def annotate(level, title, message):
    """A GitHub annotation (error/warning/notice): readable on the run page without signing in, unlike the log."""
    text = message.replace('%', '%25').replace('\r', '').replace('\n', '%0A')
    print(f'::{level} title={title}::{text}', flush=True)


def run(argv, logfile=None, check=True, env=None, stdin=None):
    """Runs a command, echoing its output to the job log and (optionally) to a file."""
    log('$ ' + ' '.join(map(str, argv)))
    proc = subprocess.Popen(list(map(str, argv)), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            env=dict(os.environ, **(env or {})), stdin=subprocess.PIPE if stdin is not None else None)
    if stdin is not None:
        proc.stdin.write(stdin)
        proc.stdin.close()
    sink = open(logfile, 'a', encoding='utf-8') if logfile else None
    tail = []
    try:
        for line in proc.stdout:
            sys.stdout.write(line)
            tail = (tail + [line.rstrip()])[-40:]
            if sink:
                sink.write(line)
    finally:
        if sink:
            sink.close()
    code = proc.wait()
    if check and code:
        raise RuntimeError(f'command failed ({code}): ' + ' '.join(map(str, argv))[:300] + '\n' + '\n'.join(tail))
    return code


def wait_port(port, seconds=120, child=None):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        with socket.socket() as s:
            s.settimeout(.2)
            if s.connect_ex(('127.0.0.1', port)) == 0:
                return
        if child is not None and child.poll() is not None:
            raise RuntimeError(f'server on port {port} exited before accepting connections')
        time.sleep(.2)
    raise TimeoutError(f'nothing listening on port {port}')


def load_ps1_ddl():
    """The CREATE TABLE statements from examples/bi/load.ps1, so the schema has a single source."""
    text = (BI / 'load.ps1').read_text(encoding='utf-8')
    m = re.search(r"\$ddl = @'\r?\n(.*?)\r?\n'@", text, re.S)
    if not m:
        raise ValueError('could not find the $ddl here-string in examples/bi/load.ps1')
    tables = re.search(r"^\$tables = (.*)$", text, re.M).group(1)
    return m.group(1), re.findall(r"'(\w+)'", tables)


DDL, TABLES = load_ps1_ddl()


def psql(conn, script=None, command=None, env=None):
    """psql from the pinned PostgreSQL image (host network), with build/bi mounted at /data."""
    argv = ['docker', 'run', '--rm', '-i', '--network', 'host', '-v', f'{DATA}:/data:ro']
    for k, v in (env or {}).items():
        argv += ['-e', f'{k}={v}']
    argv += [PG_IMAGE, 'psql', conn, '-v', 'ON_ERROR_STOP=1', '-q']
    if command:
        argv += ['-c', command]
    run(argv, stdin=script)


# ---------------------------------------------------------------- engines

def host_memory_gb():
    return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30


def pg_settings():
    """PostgreSQL settings a DBA would give an analytics server on this machine, instead of the image defaults.

    plan_cache_mode matters most: the JDBC driver prepares a statement on the server after 5 executions, and
    PostgreSQL then switches to a generic plan that ignores the bound date windows and ranges. Measured on the
    cache-proof templates, the generic plan made c02 924 ms instead of 19 ms (worst 1.56 s: the p99 that CI showed),
    c03 161 instead of 34 and c05 77 instead of 16. JIT compilation is off because these statements run for tens of
    milliseconds, where compiling costs more than it saves. Memory and parallelism follow the machine."""
    memory, cpus = host_memory_gb(), len(os.sched_getaffinity(0))
    mb = lambda gb: f'{int(gb * 1024)}MB'
    return dict(plan_cache_mode='force_custom_plan', jit='off',
                shared_buffers=mb(min(8, memory / 4)), effective_cache_size=mb(memory * 3 / 4),
                work_mem='64MB', maintenance_work_mem='1GB', random_page_cost='1.1',
                max_worker_processes=str(cpus + 4), max_parallel_workers=str(cpus),
                max_parallel_workers_per_gather=str(max(2, min(4, cpus // 2))))


# Secondary indexes for the filters the BI and cache-proof statements use (date windows, customer lookups and
# ranges); every other column filter joins a dimension. Only PostgreSQL gets them: IRDB and RAMSQL have no such DDL,
# DuckDB and ClickHouse scan columns instead.
PG_INDEXES = ('CREATE INDEX sales_date_key ON bi.sales (date_key)',
              'CREATE INDEX sales_customer_date ON bi.sales (customer_id, date_key)')


@contextlib.contextmanager
def postgres(out):
    subprocess.run(['docker', 'rm', '-f', PG_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    settings = [arg for k, v in pg_settings().items() for arg in ('-c', f'{k}={v}')]
    # Parallel workers exchange data in /dev/shm: Docker's default 64 MB is too small for parallel hash joins.
    run(['docker', 'create', '--name', PG_CONTAINER, '--network', 'host', '--shm-size', '2g',
         '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', PG_IMAGE, 'postgres', '-c', 'listen_addresses=127.0.0.1', *settings])
    yield from _postgres_started(out)


def _postgres_started(out):
    run(['docker', 'start', PG_CONTAINER])
    try:
        wait_port(PORTS['pg'])
        for _ in range(600):
            if subprocess.run(['docker', 'exec', PG_CONTAINER, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                break
            time.sleep(.1)
        else:
            raise RuntimeError('PostgreSQL did not finish starting')
        yield
    finally:
        with open(out / 'postgres-server.log', 'ab') as f:
            subprocess.run(['docker', 'logs', PG_CONTAINER], stdout=f, stderr=subprocess.STDOUT)
        subprocess.run(['docker', 'stop', '-t', '30', PG_CONTAINER], stdout=subprocess.DEVNULL)


@contextlib.contextmanager
def postgres_again(out):
    """Restarts the PostgreSQL container created earlier (its data is kept)."""
    yield from _postgres_started(out)


@contextlib.contextmanager
def server(argv, port, logfile, cwd=ROOT):
    with open(logfile, 'ab') as f:
        child = subprocess.Popen(list(map(str, argv)), cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
        try:
            try:
                wait_port(port, child=child)
            except (RuntimeError, TimeoutError) as error:
                f.flush()
                tail = Path(logfile).read_text(errors='replace')[-2500:]
                raise RuntimeError(f'{error} (exit code {child.poll()}); server output:\n{tail}') from None
            yield child
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=20)


def irdb(work, out, nocache):
    dll = next((RUNTIME / 'irdb').rglob('irdbServerConsole.dll'))
    (work / 'irdb-data').mkdir(parents=True, exist_ok=True)
    (work / 'irdb-logs').mkdir(parents=True, exist_ok=True)
    ini = work / 'irdb.ini'
    # The vendor's public lab defaults; local runs use nocache=true too (its subquery cache inflated q5 ~10x).
    ini.write_text(f'[general]\ndata_dir={(work / "irdb-data").as_posix()}\nport={PORTS["irdb"]}\n'
                   f'password=!TopSecret\nlog_dir={(work / "irdb-logs").as_posix()}\n'
                   f'nocache={str(nocache).lower()}\nLogAll=false\n')
    return server(['dotnet', dll, ini], PORTS['irdb'], out / 'irdb-server.log')


CH_IMAGE = VERSIONS['clickhouse_image']
CH_CONTAINER = 'dbmeter-bi-clickhouse'


@contextlib.contextmanager
def clickhouse(out):
    """ClickHouse server in Docker (host network, HTTP on 8123), image defaults: every core per query, query cache
    off. CLICKHOUSE_SKIP_USER_SETUP keeps the passwordless default user reachable over the network."""
    subprocess.run(['docker', 'rm', '-f', CH_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run(['docker', 'run', '-d', '--name', CH_CONTAINER, '--network', 'host', '--ulimit', 'nofile=262144:262144',
         '-e', 'CLICKHOUSE_SKIP_USER_SETUP=1', '-v', f'{DATA}:/data:ro', CH_IMAGE])
    try:
        wait_port(PORTS['clickhouse'])
        for _ in range(600):
            if subprocess.run(['docker', 'exec', CH_CONTAINER, 'clickhouse-client', '-q', 'SELECT 1'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                break
            time.sleep(.1)
        else:
            raise RuntimeError('ClickHouse did not finish starting')
        yield
    finally:
        with open(out / 'clickhouse-server.log', 'ab') as f:
            subprocess.run(['docker', 'logs', CH_CONTAINER], stdout=f, stderr=subprocess.STDOUT)
        subprocess.run(['docker', 'rm', '-f', CH_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def clickhouse_ddl():
    """The load.ps1 schema in ClickHouse types: MergeTree tables sorted by their primary key."""
    statements = []
    for stmt in (s.strip() for s in DDL.split(';') if s.strip()):
        key = re.search(r'\((\w+)', stmt).group(1)
        stmt = re.sub(r'\bTEXT\b', 'String', stmt)
        stmt = re.sub(r'\bBIGINT\b', 'Int64', re.sub(r'\bINT\b', 'Int32', stmt))
        stmt = stmt.replace(' PRIMARY KEY', '').replace(' NOT NULL', '').replace('CREATE TABLE ', 'CREATE TABLE bi.')
        statements.append(f'{stmt} ENGINE = MergeTree ORDER BY {key}')
    return statements


def load_clickhouse():
    client = ['docker', 'exec', '-i', CH_CONTAINER, 'clickhouse-client', '--multiquery']
    run(client, stdin='DROP DATABASE IF EXISTS bi; CREATE DATABASE bi;\n' + ';\n'.join(clickhouse_ddl()) + ';\n')
    for t in TABLES:
        t0 = time.monotonic()
        run(['docker', 'exec', CH_CONTAINER, 'sh', '-c',
             f"clickhouse-client --query 'INSERT INTO bi.{t} FORMAT CSV' < /data/{t}.csv"])
        log(f'{t:<11} {time.monotonic() - t0:6.1f} s')
    # One part per table, as after a quiet night: queries do not merge parts on the fly.
    run(client, stdin=''.join(f'OPTIMIZE TABLE bi.{t} FINAL;\n' for t in TABLES))


_DUCKDB_LOADER = r'''
import sys, time, duckdb
path, data, pinned, ddl, tables = sys.argv[1], sys.argv[2], sys.argv[3], sys.stdin.read(), sys.argv[4:]
if duckdb.__version__ != pinned:
    sys.exit(f"duckdb {duckdb.__version__} installed, {pinned} pinned")
con = duckdb.connect(path)
con.execute(ddl)
for t in tables:
    t0 = time.monotonic()
    con.execute(f"COPY {t} FROM '{data}/{t}.csv' (FORMAT csv, HEADER false)")
    print(f'{t:<11} {time.monotonic() - t0:6.1f} s', flush=True)
con.execute('ANALYZE')
con.execute('CHECKPOINT')
con.close()
'''


def load_duckdb(path):
    """A DuckDB database file with the load.ps1 schema (its PRIMARY KEYs become ART indexes), filled from the CSVs
    with the pinned Python package, the same DuckDB version as the pinned JDBC driver. Loaded in its own process,
    so no memory of the load stays in this one while DuckDB is measured."""
    path.parent.mkdir(parents=True, exist_ok=True)
    for old in (path, path.with_name(path.name + '.wal')):
        old.unlink(missing_ok=True)
    run([sys.executable, '-c', _DUCKDB_LOADER, path, DATA.as_posix(), VERSIONS['duckdb']['python'], *TABLES],
        stdin=DDL)


def ramsql_binary():
    return RUNTIME / 'ramsql/bin/ramsql'


SALES_SLOT = 6           # sales is the 7th table created (load.ps1); all 9 of its columns are integers
SALES_INTEGRAL_WORDS = 9


def ramsql_args(sales_rows, storage, read_only=False):
    """Server arguments; storage 'dense' (default row storage), 'compact' (integer row banks for sales, ~4x less
    memory) or 'auto' (dense if it fits this machine, else compact). Returns (args, storage used).

    By default RAMSQL keeps two row versions per row. Read-only workloads never write a second version of a sales
    row, so they get one per row plus 64K: at 50M rows the default 100M versions is refused at CREATE TABLE ("out of
    row versions for this table"; 40M rows with 80M versions is accepted), and the unused half costs memory."""
    binary = ramsql_binary()
    caps = json.loads(subprocess.check_output([binary, '--capabilities'], text=True))
    slots = caps['tables']
    budgets = list(RAMSQL_TABLE_ROWS)
    budgets[SALES_SLOT] = sales_rows
    rows = budgets + [64] * (slots - len(budgets))
    workers = min(8, len(os.sched_getaffinity(0)))
    args = ['--memory', '--insecure-local', '--port', str(PORTS['ramsql']), '--max-clients', str(RAMSQL_MAX_CLIENTS),
            '--workers', str(workers), '--work-rows', str(RAMSQL_WORK_ROWS), '--table-rows', ','.join(map(str, rows))]
    if read_only:
        versions = [max(2, count * 2) for count in rows]
        versions[SALES_SLOT] = sales_rows + 65536
        args += ['--table-versions', ','.join(map(str, versions))]
    words = [0] * slots
    words[SALES_SLOT] = SALES_INTEGRAL_WORDS
    compact = args + ['--table-integral-words', ','.join(map(str, words))]
    if caps.get('table_banks') is True:
        # Table banks (RAMSQL 0.5.0's default) already pack sales by its schema and refuse
        # --table-integral-words: the default arguments are the compact layout.
        return args, 'typed'
    if storage == 'auto':
        fits = json.loads(subprocess.check_output([binary, '--machine-capacity'] + args, text=True)).get('startup_fits')
        storage = 'dense' if fits else 'compact'
    return (compact if storage == 'compact' else args), storage


# ---------------------------------------------------------------- loading

def load_pg():
    conn = 'host=127.0.0.1 port=5432 user=postgres dbname=postgres'
    psql(conn, 'DROP SCHEMA IF EXISTS bi CASCADE; CREATE SCHEMA bi; SET search_path TO bi;\n' + DDL + '\n')
    for t in TABLES:
        t0 = time.monotonic()
        psql(conn, command=f"\\copy bi.{t} FROM '/data/{t}.csv' WITH (FORMAT csv)")
        log(f'{t:<11} {time.monotonic() - t0:6.1f} s')
    psql(conn, ';\n'.join(PG_INDEXES) + ';\n')
    psql(conn, command='VACUUM ANALYZE ' + ', '.join('bi.' + t for t in TABLES))


def load_ramsql():
    conn = f'host=127.0.0.1 port={PORTS["ramsql"]} user=postgres dbname=ramsql sslmode=disable'
    env = dict(PGTZ='UTC')
    psql(conn, DDL + '\n', env=env)
    for t in TABLES:
        t0 = time.monotonic()
        files = sorted(DATA.glob('sales_*.csv')) if t == 'sales' else [DATA / f'{t}.csv']
        for f in files:  # sales in 1M-row chunks: one RAMSQL transaction writes <= ~1M rows
            psql(conn, command=f"\\copy {t} FROM '/data/{f.name}' WITH (FORMAT csv)", env=env)
        log(f'{t:<11} {time.monotonic() - t0:6.1f} s')


def load_irdb():
    cp = ':'.join(str(ROOT / p) for p in ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar',
                                          'drivers/fastutil-8.5.15.jar', 'drivers/postgresql-42.7.4.jar'))
    run(['java', '-Xmx8g', '-cp', cp, 'dbmeter.irdb.CopyToIrdb', '--source', 'jdbc:postgresql://127.0.0.1:5432/postgres',
         '--source-user', 'postgres', '--source-password', '', '--source-schema', 'bi',
         '--target', f'jdbc:irdb://127.0.0.1:{PORTS["irdb"]}/bi', '--tables', ','.join(TABLES)])


# ---------------------------------------------------------------- memory

def process_memory(pid):
    """Resident memory of one server process: now (VmRSS) and its peak so far (VmHWM), in bytes."""
    status = Path(f'/proc/{pid}/status').read_text()
    kb = lambda key: int(re.search(rf'^{key}:\s+(\d+) kB', status, re.M).group(1)) * 1024
    return dict(rss=kb('VmRSS'), peak=kb('VmHWM'))


def postgres_memory():
    """The PostgreSQL container's memory (cgroup v2): all of it incl. page cache, its peak, and private (anon +
    shared buffers in use), plus the database size on disk."""
    read = lambda name: subprocess.check_output(['docker', 'exec', PG_CONTAINER, 'cat', f'/sys/fs/cgroup/{name}'], text=True)
    stat = dict(line.split() for line in read('memory.stat').splitlines())
    size = subprocess.check_output(['docker', 'exec', PG_CONTAINER, 'psql', '-U', 'postgres', '-h', '127.0.0.1', '-tAc',
                                    "SELECT pg_database_size('postgres')"], text=True).strip()
    peak = None
    with contextlib.suppress(subprocess.CalledProcessError):
        peak = int(read('memory.peak'))
    return dict(rss=int(stat['anon']) + int(stat['shmem']), peak=peak, cgroup_total=int(read('memory.current')),
                anon=int(stat['anon']), shmem=int(stat['shmem']), page_cache=int(stat['file']), disk=int(size))


MEMORY = []   # one record per engine and moment, see memory_report()


def record_memory(engine, moment, probe, sales_rows, **extra):
    try:
        values = probe()
    except Exception as error:  # a missing number must not stop the benchmark
        annotate('warning', f'{engine} memory', f'could not read memory {moment}: {error}')
        return
    MEMORY.append(dict(engine=engine, moment=moment, sales_rows=sales_rows, **values, **extra))
    log(f'memory {engine} {moment}: ' + json.dumps(MEMORY[-1]))


def memory_report(sales_rows):
    """Markdown table: resident memory after loading and peak during the tests, also per 1M sales rows."""
    gb = lambda b: '-' if b is None else f'{b / 2**30:.2f}'
    per = lambda b: '-' if b is None else f'{b / 2**30 / (sales_rows / 1e6):.2f}'
    lines = [f'## Memory ({sales_rows:,} sales rows; GB)', '',
             '| engine | after load | per 1M rows | peak during tests | peak per 1M rows | notes |',
             '|---|---:|---:|---:|---:|---|']
    for engine in dict.fromkeys(r['engine'] for r in MEMORY):
        loaded = next((r for r in MEMORY if r['engine'] == engine and r['moment'] == 'after load'), {})
        final = next((r for r in MEMORY if r['engine'] == engine and r['moment'] == 'after tests'), {})
        peak = max(filter(None, (loaded.get('peak'), final.get('peak'), final.get('rss'))), default=None)
        note = loaded.get('note', '')
        if engine == 'PostgreSQL' and loaded:
            note = (f"private memory (anon + shared buffers); container total incl. page cache {gb(loaded['cgroup_total'])}, "
                    f"database on disk {gb(loaded['disk'])}")
        lines.append(f"| {engine} | {gb(loaded.get('rss'))} | {per(loaded.get('rss'))} | {gb(peak)} | {per(peak)} | {note} |")
    lines.append('')
    lines.append('Resident memory of the server process (IRDB, RAMSQL) or PostgreSQL container, read from Linux '
                 '(/proc VmRSS/VmHWM, cgroup memory.stat). Per 1M rows = total / sales rows in millions; the dimension '
                 'tables (about 240k rows) and the engine\'s fixed overhead are included.')
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------- the suite (= run_load.ps1)

def run_suite(engine, clients, duration, warmup, rw_clients, env, dataset):
    out = ROOT / 'reports/bi' / engine / (datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-cacheproof')
    out.mkdir(parents=True, exist_ok=True)
    cfg = BI / f'{engine}.properties'
    sql_dir = 'sql-nocache-irdb' if engine == 'irdb' else 'sql-nocache'
    tags = ['--set', f'bi.sql={sql_dir}', '--set', 'run.tag.variant=cacheproof',
            '--set', f'run.tag.dataset={dataset}', '--set', 'run.tag.mix=bi19', '--set', 'run.tag.host=github-actions']
    if engine == 'irdb':
        tags += ['--set', 'run.tag.not_busted=q05;q09']
    java = ['java', '-Duser.timezone=UTC', '-jar', ROOT / 'build/dbmeter.jar']
    failures = 0
    failures += bool(run(java + ['check', '-c', cfg, '--junit', out / 'checks.xml'], out / 'checks.txt', check=False, env=env))
    for n in clients:
        log(f'\n===== {engine} BI mix (cacheproof), {n} client(s) =====')
        run(java + ['load', '-c', cfg, '--set', f'load.threads={n}', '--set', f'load.duration={duration}',
                    '--set', f'load.warmup={warmup}', '--run-id', f'cacheproof-bi-{engine}-{n}', '--node', 'local',
                    '--out', out / f'bi-{n}'] + tags, out / f'bi-{n}.txt', check=False, env=env)
    log(f'\n===== {engine} read/write invariant, {rw_clients} clients =====')
    run(java + ['load', '-c', cfg, '--only', 'rw_transfer,rw_audit', '--set', f'load.threads={rw_clients}',
                '--set', 'load.duration=30s', '--set', 'load.warmup=5s', '--run-id', f'rw-{engine}', '--node', 'local',
                '--out', out / 'rw'] + tags[:4] + ['--set', f'run.tag.dataset={dataset}', '--set', 'run.tag.mix=rw',
                                                   '--set', 'run.tag.host=github-actions'],
        out / 'rw.txt', check=False, env=env)
    run(java + ['check', '-c', cfg, '--only', 'z_accounts'], out / 'rw-final.txt', check=False, env=env)
    annotate('notice', f'{engine} results', engine_summary(out, clients))
    return failures


def engine_summary(out, clients):
    """The checks line and each run's TOTAL row (count, errors, wrong, rows, q/s, latencies), as dbMeter printed them."""
    lines = []
    for name in ['checks'] + [f'bi-{n}' for n in clients] + ['rw', 'rw-final']:
        with contextlib.suppress(OSError):
            text = (out / f'{name}.txt').read_text(encoding='utf-8', errors='replace')
            picked = [l for l in text.splitlines() if re.match(r'\s*\d+ check\(s\)', l) or l.startswith(('TOTAL', 'rw_'))
                      or l.startswith('  rw_transfer ') or 'Exception' in l or l.startswith('FAIL')]
            lines.append(f'[{name}] ' + (' / '.join(re.sub(r'\s+', ' ', l.strip()) for l in picked[:6]) or 'no summary line'))
    return '\n'.join(lines)


def host_info():
    info = dict(cpus=os.cpu_count(), affinity=len(os.sched_getaffinity(0)))
    with contextlib.suppress(OSError):
        mem = Path('/proc/meminfo').read_text()
        info['mem_total_gb'] = round(int(re.search(r'MemTotal:\s+(\d+)', mem).group(1)) / 1024 / 1024, 1)
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        info['cpu_model'] = re.search(r'model name\s*:\s*(.*)', Path('/proc/cpuinfo').read_text()).group(1)
    info['runner'] = os.environ.get('RUNNER_NAME', '')
    info['image'] = f"{os.environ.get('ImageOS', '')} {os.environ.get('ImageVersion', '')}".strip()
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--engines', default='pg,irdb,ramsql')
    ap.add_argument('--clients', default='1,8,32,48')
    ap.add_argument('--duration', default='60s')
    ap.add_argument('--warmup', default='15s')
    ap.add_argument('--rw-clients', type=int, default=32)
    ap.add_argument('--irdb-subquery-cache', action='store_true', help='IRDB nocache=false (local runs use nocache=true)')
    ap.add_argument('--sales-rows', type=int, default=2_000_000, help='rows in the sales fact table (gen.py)')
    ap.add_argument('--ramsql-storage', choices=('auto', 'dense', 'compact'), default='auto',
                    help='RAMSQL sales storage: compact = integer row banks (--table-integral-words); auto = dense if it fits')
    a = ap.parse_args()
    rows = a.sales_rows
    dataset = f'bi-{rows / 1e6:g}M-sales'
    engines = [e.strip() for e in a.engines.split(',') if e.strip()]
    clients = [int(c) for c in a.clients.split(',')]
    work = RUNTIME / 'bi-work'
    work.mkdir(parents=True, exist_ok=True)
    meta = ROOT / 'reports/bi'
    meta.mkdir(parents=True, exist_ok=True)
    # Only this run's results: the tracked history holds local Windows runs, which must not mix into the comparison.
    for name in ('all_runs.csv', 'all_checks.csv'):
        with contextlib.suppress(FileNotFoundError):
            (ROOT / 'results' / name).unlink()

    run([sys.executable, '-I', BI / 'gen.py', str(rows)])
    version = subprocess.check_output([ramsql_binary(), '--version'], text=True).split()[-1]
    rargs, storage = ramsql_args(rows, a.ramsql_storage)
    label = f'RAMSQL {version} (Linux CI' + (', compact storage)' if storage == 'compact' else ')')
    info = dict(host=host_info(), sales_rows=rows, ramsql_label=label, ramsql_storage=storage, ramsql_args=rargs,
                postgres_image=PG_IMAGE, irdb=VERSIONS['irdb']['version'], irdb_nocache=not a.irdb_subquery_cache,
                clients=clients, duration=a.duration, warmup=a.warmup)
    info['ramsql_machine_capacity'] = json.loads(subprocess.check_output(
        [ramsql_binary(), '--machine-capacity'] + info['ramsql_args'], text=True))
    (meta / 'ci-run.json').write_text(json.dumps(info, indent=2) + '\n')
    log(json.dumps(info['host']))

    failures, errors = 0, []

    def phase(name, body):
        nonlocal failures
        log(f'\n########## {name} ##########')
        try:
            failures += body() or 0
        except Exception as error:  # report it, then go on with the other engines
            errors.append(name)
            annotate('error', f'{name} failed', ''.join(traceback.format_exception_only(error))[-3500:])
            traceback.print_exc()

    def pg_phase():
        with postgres(meta):
            load_pg()
            if 'pg' in engines:
                record_memory('PostgreSQL', 'after load', postgres_memory, rows)
                result = run_suite('pg', clients, a.duration, a.warmup, a.rw_clients, {}, dataset)
                record_memory('PostgreSQL', 'after tests', postgres_memory, rows)
                return result

    def irdb_phase():
        with irdb(work, meta, nocache=not a.irdb_subquery_cache) as child:
            with postgres_again(meta):                      # source for CopyToIrdb only, stopped before timing
                load_irdb()
            disk = sum(f.stat().st_size for f in (work / 'irdb-data').rglob('*') if f.is_file())
            record_memory('IRDB', 'after load', lambda: process_memory(child.pid), rows,
                          disk=disk, note=f'data files on disk {disk / 2**30:.2f} GB')
            result = run_suite('irdb', clients, a.duration, a.warmup, a.rw_clients, {}, dataset)
            record_memory('IRDB', 'after tests', lambda: process_memory(child.pid), rows)
            return result

    def ramsql_phase():
        cap = info['ramsql_machine_capacity']
        annotate('notice', 'RAMSQL capacity', f"startup_fits={cap.get('startup_fits')}, startup region "
                 f"{cap.get('startup_region_bytes', 0) / 2**30:.2f} GB, available {cap.get('available_physical', 0) / 2**30:.2f} GB, "
                 f"read_workers={cap.get('read_workers')}; args: {' '.join(info['ramsql_args'])}")
        if cap.get('startup_fits') is False:
            raise RuntimeError('RAMSQL reports that its startup region does not fit this machine')
        with server([ramsql_binary()] + info['ramsql_args'], PORTS['ramsql'], meta / 'ramsql-server.log') as child:
            t0 = time.monotonic()
            load_ramsql()
            log(f'Loaded in {time.monotonic() - t0:.0f} s')
            record_memory('RAMSQL', 'after load', lambda: process_memory(child.pid), rows,
                          reserved=cap.get('startup_region_bytes'),
                          note=f"{storage} storage; reserves {cap.get('startup_region_bytes', 0) / 2**30:.2f} GB at startup")
            result = run_suite('ramsql', clients, a.duration, a.warmup, a.rw_clients, dict(RAMSQL_LABEL=label), dataset)
            record_memory('RAMSQL', 'after tests', lambda: process_memory(child.pid), rows)
            return result

    if 'pg' in engines or 'irdb' in engines:
        phase('PostgreSQL' if 'pg' in engines else 'PostgreSQL load (IRDB source)', pg_phase)
    if 'irdb' in engines:
        phase('IRDB', irdb_phase)
    subprocess.run(['docker', 'rm', '-f', PG_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if 'ramsql' in engines:
        phase('RAMSQL', ramsql_phase)

    memory = memory_report(rows)
    (meta / 'memory.json').write_text(json.dumps(MEMORY, indent=2) + '\n')
    annotate('notice', f'Memory, {rows:,} sales rows', memory)
    run([sys.executable, '-I', ROOT / 'results/collect.py'])
    # results/latest_comparison.md is tracked (the local runs); only use it if compare.py rewrote it in this run.
    comparison = ROOT / 'results/latest_comparison.md'
    before = comparison.stat().st_mtime if comparison.exists() else None
    if 'ramsql' in engines and 'RAMSQL' not in errors:
        run([sys.executable, '-I', ROOT / 'results/compare.py', '--engine', label], check=False)
    fresh = comparison.exists() and comparison.stat().st_mtime != before
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        h = info['host']
        with open(summary, 'a', encoding='utf-8') as f:
            f.write(f"**{rows:,} sales rows.** Runner: {h.get('cpus')} CPUs ({h.get('cpu_model', '?')}), "
                    f"{h.get('mem_total_gb', '?')} GB RAM, {h.get('image', '')}. IRDB nocache={str(info['irdb_nocache']).lower()}. "
                    f"RAMSQL server: `{' '.join(info['ramsql_args'])}`\n\n")
            f.write(memory + '\n')
            f.write(comparison.read_text(encoding='utf-8') if fresh else 'No comparison was produced in this run.\n')
    if fresh:
        text = comparison.read_text(encoding='utf-8')
        m = re.search(r'## Throughput.*?(?=\n## Latency)', text, re.S)
        annotate('notice', 'Throughput (q/s)', m.group(0) if m else text[:3000])
    if errors:
        sys.exit('failed phases: ' + ', '.join(errors))
    if failures:
        sys.exit(f'{failures} engine(s) failed their correctness checks')


if __name__ == '__main__':
    main()

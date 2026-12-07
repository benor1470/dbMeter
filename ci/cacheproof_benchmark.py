"""Cache-proof comparison: PostgreSQL, IRDB and RAMSQL on 14 BI templates with a fresh, verified answer per execution.

Every timed execution binds a parameter row that no other execution against the same server process used: each
(trial, client count) run reads its own disjoint pool (ci/cacheproof.py), and the run is declared invalid if the
measured execution count shows the pool could have wrapped. The parameters change the answer, and every answer is
checked against a fingerprint computed independently with numpy, so neither a result cache nor a summary built
for one fixed query can produce a correct answer without doing the work.

Data, loading and servers are those of the BI suite (ci/bi_benchmark.py, examples/bi): one engine active at a
time. Results: reports/cacheproof/summary.{json,md}, the raw dbMeter reports beside them, and the job summary.

    python ci/cacheproof_benchmark.py --sales-rows 1000000 --profile qualification
"""
import argparse
import json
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
ENGINES = ('postgres', 'irdb', 'ramsql')
LABELS = dict(postgres='PostgreSQL', irdb='IRDB', ramsql='RAMSQL')
PROFILES = {'smoke': dict(trials=1, ramp=1, warmup=2, duration=3),
            'qualification': dict(trials=3, ramp=5, warmup=15, duration=60)}
MIN_RATIO = 2.0
FINGERPRINTS = ('f_sales', 'f_sales2', 'f_dims', 'f_dim_sums', 'f_days')


def connection(engine):
    if engine == 'postgres':
        return ['driver.jar=' + (ROOT / 'drivers/postgresql-42.7.4.jar').as_posix(),
                f'jdbc.url=jdbc:postgresql://127.0.0.1:{bi.PORTS["pg"]}/postgres', 'jdbc.user=postgres',
                'jdbc.password=', 'connection.init.sql=SET search_path TO bi']
    if engine == 'irdb':
        jars = ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar')
        return ['driver.jar=' + ','.join((ROOT / j).as_posix() for j in jars),
                f'jdbc.url=jdbc:irdb://127.0.0.1:{bi.PORTS["irdb"]}/bi', 'jdbc.user=default',
                'jdbc.password=${env:IRDB_PASSWORD:-!TopSecret}']
    return ['driver.jar=' + (ROOT / 'drivers/postgresql-42.7.4.jar').as_posix(),
            f'jdbc.url=jdbc:postgresql://127.0.0.1:{bi.PORTS["ramsql"]}/ramsql', 'jdbc.user=postgres',
            'jdbc.password=', 'jdbc.prop.sslmode=disable']


def write_configs(workload, expected_dir, slices):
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


def run_engine(engine, workload, profile, clients, env):
    """Checks, then every trial and client count on its own parameter slice. Returns the engine's record."""
    out = OUT / engine
    out.mkdir(parents=True, exist_ok=True)
    java = ['java', '-Duser.timezone=UTC', '-jar', ROOT / 'build/dbmeter.jar']
    record = dict(engine=engine, runs=[])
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
            bi.run(java + ['load', '--skip-setup', '-c', workload / f'{engine}-load-{slice_}.properties',
                           '--set', f'load.threads={n}', '--set', f'load.rampUp={policy["ramp"]}s',
                           '--set', f'load.warmup={policy["warmup"]}s', '--set', f'load.duration={policy["duration"]}s',
                           '--set', 'run.tag.variant=cacheproof', '--run-id', f'cacheproof-{engine}-{name}',
                           '--node', 'local', '--out', out / name], out / f'{name}.txt', check=False, env=env)
            report = out / name / 'local.json'
            record['runs'].append(dict(trial=trial + 1, clients=n, slice=slice_,
                                       report=str(report.relative_to(OUT)) if report.exists() else None))
    return record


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
    issues, rows = [], []
    per = {}
    for engine, record in records.items():
        if record.get('error'):
            issues.append(f"{LABELS[engine]}: {record['error']}")
        if not record.get('checks_passed'):
            issues.append(f'{LABELS[engine]}: cache-proof correctness checks failed (see {engine}/checks.txt)')
        for run in record.get('runs', []):
            key = (engine, run['clients'])
            if not run['report']:
                issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: no report")
                continue
            r = read_run(run, policy, pool)
            per.setdefault(key, []).append(r)
            for kind in ('errors', 'wrong'):
                if r[kind]:
                    issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: {r[kind]} {kind}")
            if r['exhausted']:
                issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: parameter pool of "
                              f"{pool:,} may have wrapped for {', '.join(r['exhausted'])}; rerun with a larger --pool")
            if r['missing']:
                issues.append(f"{LABELS[engine]} trial {run['trial']}, {run['clients']} clients: no successful "
                              f"execution of {', '.join(r['missing'])}")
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
        e = row['engines']
        refs = [e[r]['median_qps'] for r in ('postgres', 'irdb') if r in e]
        if 'ramsql' in e and refs:
            row['ratio_to_fastest'] = e['ramsql']['median_qps'] / max(refs)
            row['advantage'] = (row['ratio_to_fastest'] >= MIN_RATIO and len(refs) == 2 and
                                e['ramsql']['min_qps'] > max(e[r]['max_qps'] for r in ('postgres', 'irdb')))
        rows.append(row)
    valid = not issues
    return dict(schema=1, profile=profile, policy=policy, pool=pool, clients=clients, valid=valid, issues=issues,
                rows=rows, templates=[t.name for t in cacheproof.TEMPLATES], **meta)


def markdown(summary):
    lines = ['# Cache-proof comparison: a new, verified answer for every execution', '',
             ('**Valid evidence.**' if summary['valid'] else '**INVALID OR INCOMPLETE — see the issues below.**'), '',
             f"{summary['sales_rows']:,} sales rows; {len(summary['templates'])} query templates picked at random per "
             f"execution; {summary['policy']['trials']} trial(s) of {summary['policy']['duration']} s measured per client "
             f"count; RAMSQL {summary.get('ramsql_storage', '?')} storage; {summary['pool']:,} distinct parameter rows per template and run, never reused against the same "
             'server process. Every execution was checked against an independently computed fingerprint.', '',
             '| Clients | RAMSQL q/s | PostgreSQL q/s | IRDB q/s | RAMSQL / fastest reference | p99 ms (RAMSQL · PG · IRDB) |',
             '| ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in summary['rows']:
        e = row['engines']
        cell = lambda engine: f"{e[engine]['median_qps']:,.1f}" if engine in e else 'not scored'
        p99 = ' · '.join(f"{e[x]['median_p99_ms']:.1f}" if x in e else '-' for x in ('ramsql', 'postgres', 'irdb'))
        ratio = row.get('ratio_to_fastest')
        ratio = '-' if ratio is None else (f'**{ratio:.2f}×**' if ratio >= MIN_RATIO else f'{ratio:.2f}×')
        lines.append(f"| {row['clients']} | {cell('ramsql')} | {cell('postgres')} | {cell('irdb')} | {ratio} | {p99} |")
    last = summary['rows'][-1] if summary['rows'] else None
    if last and last['engines']:
        lines += ['', f"### Per template, {last['clients']} clients (median q/s)", '',
                  '| Template | RAMSQL | PostgreSQL | IRDB |', '| --- | ---: | ---: | ---: |']
        for name in summary['templates']:
            cells = [f"{last['engines'][x]['templates'][name]:,.1f}" if x in last['engines'] else '-'
                     for x in ('ramsql', 'postgres', 'irdb')]
            lines.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    lines += ['', 'Ratios are against the faster of PostgreSQL and IRDB; bold marks at least 2×. Each template\'s SQL '
              'is in ci/cacheproof.py.', '']
    if summary['issues']:
        lines += ['Issues:', ''] + ['- ' + i for i in summary['issues']] + ['']
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--sales-rows', type=int, default=1_000_000)
    ap.add_argument('--profile', choices=PROFILES, default='qualification')
    ap.add_argument('--clients', default='1,8')
    ap.add_argument('--pool', type=int, default=8000, help='parameter rows per template and timed run')
    ap.add_argument('--engines', default=','.join(ENGINES))
    a = ap.parse_args()
    clients = [int(c) for c in a.clients.split(',')]
    engines = [e for e in a.engines.split(',') if e]
    slices = PROFILES[a.profile]['trials'] * len(clients)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)

    # The BI generator writes expected results next to itself, so run a copy: the checkout stays untouched.
    gen_root = RUNTIME / 'cacheproof-gen'
    shutil.rmtree(gen_root, ignore_errors=True)
    (gen_root / 'examples/bi').mkdir(parents=True)
    shutil.copy(ROOT / 'examples/bi/gen.py', gen_root / 'examples/bi/gen.py')
    bi.DATA = gen_root / 'build/bi'
    bi.run([sys.executable, '-I', gen_root / 'examples/bi/gen.py', str(a.sales_rows)], OUT / 'generator.log')

    workload = RUNTIME / 'cacheproof-workload'
    shutil.rmtree(workload, ignore_errors=True)
    t0 = time.monotonic()
    generator = subprocess.Popen([sys.executable, ROOT / 'ci/cacheproof.py', workload, '--sales-rows', str(a.sales_rows),
                                  '--slices', str(slices), '--pool', str(a.pool)],
                                 stdout=open(OUT / 'workload.log', 'w'), stderr=subprocess.STDOUT)

    ready = []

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
            write_configs(workload, expected, slices)
            bi.log(f'workload ready after {time.monotonic() - t0:.0f} s')
            ready.append(True)

    version = subprocess.check_output([bi.ramsql_binary(), '--version'], text=True).split()[-1]
    source = bi.VERSIONS['ramsql']
    irdb_cache = bi.VERSIONS['irdb'].get('subquery_cache', True)
    meta = dict(sales_rows=a.sales_rows, ramsql_version=version,
                irdb_subquery_cache=irdb_cache, postgres_image=bi.PG_IMAGE, host=bi.host_info(),
                run_url=f"{os.environ.get('GITHUB_SERVER_URL', '')}/{os.environ.get('GITHUB_REPOSITORY', '')}"
                        f"/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}")
    records = {}
    work = RUNTIME / 'cacheproof-irdb'

    def phase(engine, body):
        bi.log(f'\n########## {LABELS[engine]} ##########')
        try:
            records[engine] = body()
        except Exception as error:   # report it and go on with the other engines
            records[engine] = dict(engine=engine, error=''.join(traceback.format_exception_only(error)).strip()[-1500:])
            bi.annotate('error', f'{LABELS[engine]} failed', records[engine]['error'])
            traceback.print_exc()

    profile, env = a.profile, {}

    def pg_phase():
        with bi.postgres(OUT):
            bi.load_pg()
            workload_ready()
            if 'postgres' in engines:
                return run_engine('postgres', workload, profile, clients, env)

    def irdb_phase():
        with bi.irdb(work, OUT, nocache=not irdb_cache):
            with bi.postgres_again(OUT):   # source for CopyToIrdb only, stopped before timing
                bi.load_irdb()
            return run_engine('irdb', workload, profile, clients, env)

    def ramsql_phase():
        # Decide the storage now, not at start-up: an hour of PostgreSQL and IRDB leaves less memory free. Dense
        # rows if they fit this machine now, else compact integer banks; a start rejected for its memory budget
        # is retried once with compact banks. Every attempt is recorded.
        attempts = meta['ramsql_attempts'] = []
        for storage in ('auto', 'compact'):
            args, used = bi.ramsql_args(a.sales_rows, storage)
            if source.get('reactor_cpu_locality') is True:
                args.append('--reactor-cpu-locality')
            capacity = json.loads(subprocess.check_output([bi.ramsql_binary(), '--machine-capacity'] + args, text=True))
            attempts.append(dict(storage=used, args=args, capacity=capacity))
            meta.update(ramsql_args=args, ramsql_storage=used)
            bi.log(f'RAMSQL {used} storage: ' + json.dumps(attempts[-1]))
            try:
                with bi.server([bi.ramsql_binary()] + args, bi.PORTS['ramsql'], OUT / 'ramsql-server.log'):
                    bi.load_ramsql()
                    workload_ready()
                    return run_engine('ramsql', workload, profile, clients, env)
            except RuntimeError as error:
                attempts[-1]['error'] = str(error)[-500:]
                if used == 'compact' or 'BudgetExceeded' not in str(error):
                    raise

    phase('postgres', pg_phase)
    if records.get('postgres') is None:
        records.pop('postgres', None)
    if 'irdb' in engines:
        phase('irdb', irdb_phase)
    subprocess.run(['docker', 'rm', '-f', bi.PG_CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if 'ramsql' in engines:
        phase('ramsql', ramsql_phase)

    summary = summarize(records, profile, clients, a.pool, meta)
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

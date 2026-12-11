#!/usr/bin/env python3
"""Local scale probe: how RAMSQL's cache-proof query cost grows with the sales table.

For each sales row count, writes the cache-proof data (examples/bi/gen.py dimensions, sales from the numpy oracle,
exactly what CI loads), starts RAMSQL with the arguments the cache-proof suites give it (read-only, typed storage,
--reactor-cpu-locality on the pinned CPUs, --result-rows 32768), loads it with psql, and runs every template with
fresh parameters, each wrapped in its fingerprint check (a wrong answer fails the probe). Prints the median time per
template and per million sales rows, so a cost that grows faster than the data stands out.

    python3 ci/scale_probe.py --binary BIN [--binary BIN2] --rows 4000000,8000000,16000000 [--runs 5]

Not a benchmark: one client, no references. CI's cache-proof suites are the evidence; this finds where to look.
Needs numpy, psql and taskset; data goes to build/scale/<rows>/ (about 1.2 GB per 16M rows), reused across runs.
"""
import argparse
import json
import random
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ci'))
import bi_benchmark as bi   # noqa: E402
import cacheproof           # noqa: E402

CPUS = '0-3'
PORT = 55470
PLACEHOLDER = re.compile(r':\{(\w+)(?::\w+)?\}')


def data_for(rows):
    folder = ROOT / 'build/scale' / str(rows)
    if (folder / 'done').exists():
        return folder
    shutil.rmtree(folder, ignore_errors=True)
    gen_root = folder / 'gen'
    (gen_root / 'examples/bi').mkdir(parents=True)
    shutil.copy(ROOT / 'examples/bi/gen.py', gen_root / 'examples/bi/gen.py')
    # gen.py writes the dimension tables (fixed sizes) to gen/build/bi; the oracle then writes every sales row.
    subprocess.run([sys.executable, '-I', str(gen_root / 'examples/bi/gen.py'), '200000'], check=True,
                   stdout=subprocess.DEVNULL)
    data = gen_root / 'build/bi'
    for stale in data.glob('sales*.csv'):
        stale.unlink()
    started = time.monotonic()
    cacheproof.write_sales(cacheproof.Data(rows), data, gen_root / 'examples/bi/expected')
    (data / 'sales.csv').unlink()   # the chunks are what RAMSQL loads
    print(f'  wrote {rows:,} sales rows in {time.monotonic() - started:.0f} s', flush=True)
    (folder / 'done').write_text('')
    return folder


def psql(*args, **kw):
    result = subprocess.run(['psql', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres', '-d', 'ramsql',
                             '-v', 'ON_ERROR_STOP=1', '-X'] + list(args), text=True,
                            **({'capture_output': True} | kw))
    if result.returncode != 0:
        raise RuntimeError(f'psql failed: {(result.stderr or "")[-1500:]}')
    return result


def start(binary, rows, log, extra=()):
    bi.ramsql_binary = lambda: Path(binary)
    args, _ = bi.ramsql_args(rows, 'auto', read_only=True)
    args[args.index('--port') + 1] = str(PORT)
    args[args.index('--workers') + 1] = str(len(range(*map(int, CPUS.split('-')))) + 1)
    args += ['--reactor-cpu-locality', '--result-rows', '32768'] + list(extra)
    child = subprocess.Popen(['taskset', '-c', CPUS, binary] + args, stdout=log, stderr=subprocess.STDOUT)
    for _ in range(300):
        if child.poll() is not None:
            raise RuntimeError(f'{binary} exited {child.returncode}')
        if subprocess.run(['pg_isready', '-q', '-h', '127.0.0.1', '-p', str(PORT)]).returncode == 0:
            return child
        time.sleep(0.2)
    child.kill()
    raise RuntimeError('RAMSQL did not start')


def load(folder):
    data = folder / 'gen/build/bi'
    psql('-q', input=bi.DDL + '\n')
    for table in bi.TABLES:
        files = sorted(data.glob('sales_*.csv'), key=lambda p: int(p.stem.split('_')[1])) if table == 'sales' \
            else [data / f'{table}.csv']
        for f in files:
            psql('-q', '-c', f"\\copy {table} FROM '{f}' WITH (FORMAT csv)", env={'PGTZ': 'UTC', 'PATH': '/usr/bin:/bin'})


def literal(value):
    return "'" + value.replace("'", "''") + "'" if isinstance(value, str) else str(int(value))


def statements(rows, runs, db, seed):
    """Per template: `runs` wrapped statements with literal parameters and their expected fingerprints."""
    out = {}
    for index, template in enumerate(cacheproof.TEMPLATES):
        rng = random.Random(seed * 1000 + index)
        wrapped = cacheproof.wrapped(template)
        texts = []
        while len(texts) < runs:
            params = cacheproof.t_id_range(rng, rows) if template.params is None else template.params(rng)
            n, sa, sw = cacheproof.fingerprint(template.oracle(db, params))
            values = dict(cacheproof.sql_params(params), e_n=n, e_sa=sa, e_sw=sw)
            texts.append(PLACEHOLDER.sub(lambda m: literal(values[m.group(1)]), wrapped))
        out[template.name] = texts
    return out


def run(texts):
    """Times each statement in one session; every answer must be the fingerprint's 1."""
    script = '\\timing on\n' + ''.join(t.rstrip().rstrip(';') + ';\n' for t in texts)
    result = psql('-At', input=script)
    lines = [l for l in result.stdout.splitlines() if l.strip()]
    answers = [l for l in lines if not l.startswith('Time:') and not l.startswith('Timing')]
    times = [float(l.split()[1]) for l in lines if l.startswith('Time:')]
    if len(answers) != len(texts) or any(a != '1' for a in answers):
        raise RuntimeError(f'wrong answers: {answers}')
    return times


def throughput(texts, clients, seconds):
    """`clients` psql sessions (pinned with the server) each loop over every template's statements for `seconds`;
    returns queries/s. Answers are checked as in run()."""
    statements = [t for group in texts.values() for t in group]
    rng = random.Random(7)
    procs = []
    for c in range(clients):
        order = statements[:]
        rng.shuffle(order)
        script = ''.join(t.rstrip().rstrip(';') + ';\n' for t in order * 200)
        procs.append(subprocess.Popen(['taskset', '-c', CPUS, 'psql', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres',
                                       '-d', 'ramsql', '-X', '-At', '-v', 'ON_ERROR_STOP=1'],
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        procs[-1].script = script
    import threading
    counts = [0] * clients
    bad = []
    def feed(i, proc):
        proc.stdin.write(proc.script)
        proc.stdin.close()
    def drain(i, proc):
        for line in proc.stdout:
            if line.strip() == '1':
                counts[i] += 1
            elif line.strip():
                bad.append(line.strip())
    threads = [threading.Thread(target=f, args=(i, p), daemon=True) for i, p in enumerate(procs) for f in (feed, drain)]
    for t in threads:
        t.start()
    time.sleep(3)
    start, before = time.monotonic(), sum(counts)
    time.sleep(seconds)
    done = sum(counts) - before
    elapsed = time.monotonic() - start
    for proc in procs:
        proc.kill()
    if bad:
        raise RuntimeError(f'wrong answers under load: {bad[:5]}')
    return done / elapsed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--binary', action='append', required=True)
    ap.add_argument('--rows', default='4000000,8000000,16000000')
    ap.add_argument('--runs', type=int, default=5)
    ap.add_argument('--templates', default='all', help='comma-separated template names')
    ap.add_argument('--clients', type=int, default=0, help='also measure throughput with this many clients')
    ap.add_argument('--seconds', type=int, default=20)
    ap.add_argument('--server-arg', action='append', default=[], help='extra RAMSQL argument (repeat)')
    ap.add_argument('--out', type=Path, default=ROOT / 'build/scale-probe.json')
    a = ap.parse_args()
    report = {}
    for rows in map(int, a.rows.split(',')):
        folder = data_for(rows)
        db = cacheproof.Data(rows).prepare()
        texts = statements(rows, a.runs + 1, db, seed=rows % 9973)
        del db
        if a.templates != 'all':
            texts = {k: v for k, v in texts.items() if k in a.templates.split(',')}
        for binary in a.binary:
            log = open(folder / f'{Path(binary).name}-server.log', 'w')
            child = start(binary, rows, log, a.server_arg)
            try:
                started = time.monotonic()
                load(folder)
                print(f'{Path(binary).name} {rows:,} rows: loaded in {time.monotonic() - started:.0f} s', flush=True)
                if a.clients:
                    qps = throughput(texts, a.clients, a.seconds)
                    report.setdefault(f'throughput/{a.clients}', {}).setdefault(Path(binary).name, {})[rows] = qps
                    print(f'  {a.clients} clients: {qps:,.1f} q/s, template mix', flush=True)
                for name, group in texts.items():
                    times = run(group)[1:]   # the first run of each template warms it
                    median = statistics.median(times)
                    report.setdefault(name, {}).setdefault(Path(binary).name, {})[rows] = median
                    print(f'  {name:<22} {median:9.1f} ms   {median * 1e6 / rows:7.2f} ns/row', flush=True)
            finally:
                child.terminate()
                child.wait(30)
                log.close()
    a.out.write_text(json.dumps(report, indent=1))
    print(f'\nms per template ({a.out}):')
    names = [Path(b).name for b in a.binary]
    sizes = sorted({r for t in report.values() for b in t.values() for r in b})
    print(f'{"template":<22}' + ''.join(f'{n[-14:]:>16}@{s // 1_000_000}M' for n in names for s in sizes))
    for name, per in report.items():
        print(f'{name:<22}' + ''.join(f'{per.get(n, {}).get(s, float("nan")):>19.1f}' for n in names for s in sizes))


if __name__ == '__main__':
    main()

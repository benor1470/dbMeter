"""Fast local loop: is a RAMSQL build still ahead at every dbMeter gate?

Diagnostic only: never qualification evidence. Performance claims still come from the
ramsql-live-benchmarks workflow.

The gate is "RAMSQL at least 2x the fastest reference engine, per case". Reference engines
are not run here. Instead ci/local_gate_targets.json records, from one CI run, each case's
RAMSQL rate and fastest reference rate on the same runner. From those, each case needs a
speedup over the CI-measured RAMSQL build (the baseline) of

    required = 2 * fastest_reference / ramsql_ci

This script runs the baseline binary and a candidate binary side by side on this machine
(same server arguments as CI, same original dbMeter workload, short alternating trials) and
reports candidate/baseline against that requirement. A case passes locally when the
candidate's median speedup over the baseline is at least `required`.

    python3 ci/local_gates.py --baseline BIN --candidate BIN [--cases filter,pk] [--seconds 10]

Needs: build/dbmeter.jar (build.sh), build/size-scaling (examples/size-scaling/gen.py),
drivers/postgresql-42.7.4.jar, psql on PATH, java on PATH (or JAVA), taskset.

The baseline is the workflow's `ramsql-benchmark-binary` artifact of the targets' run. A
candidate is built the same way from a RAMSQL checkout:

    sig build -Doptimize=ReleaseFast -Dtarget=x86_64-linux-musl -Dlink-libc=false -Dcolumns=9 \
        -Dintegral-version-banks=true -Dtables=32 -Dtext-bytes=200
"""
import argparse
import json
import os
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ci'))
from live_benchmark import fresh_seed  # noqa: E402
TARGETS = Path(__file__).resolve().parent / 'local_gate_targets.json'
SIZES = (100, 512, 1000, 10000, 100000, 1000000)
SLOTS = 32


def free_port():
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        return probe.getsockname()[1]


def wait_port(port, child, seconds=60):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if child.poll() is not None:
            raise RuntimeError(f'RAMSQL exited {child.returncode} before listening')
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=1):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError('RAMSQL did not listen in time')


def size_scaling_args(port, workers):
    # The arguments the size-scaling campaign gives RAMSQL 0.5.0 (campaign.json ramsql_server_arguments).
    rows = list(SIZES) + [1] * (SLOTS - len(SIZES))
    versions = [2 * value for value in rows]
    return ['--serve', '--memory', '--insecure-local', '--port', str(port), '--workers', str(workers),
            '--max-clients', '12', '--idle-ms', '300000',
            '--table-rows', ','.join(map(str, rows)), '--table-versions', ','.join(map(str, versions)),
            '--work-rows', '4096', '--result-rows', '2048', '--reactor-cpu-locality']


class Server:
    def __init__(self, name, binary, sizes, workers, log_dir):
        self.name, self.binary, self.port = name, binary, free_port()
        self.log = open(log_dir / f'{name}-server.log', 'w')
        self.child = subprocess.Popen(pinned([str(binary)] + size_scaling_args(self.port, workers)),
                                      stdout=self.log, stderr=subprocess.STDOUT)
        wait_port(self.port, self.child)
        for size in sizes:
            started = time.monotonic()
            # As CI does: a fresh server has no table to drop, so the DROP prelude is left out (fresh_seed).
            source = log_dir / f'fresh-t_{size}.sql'
            if not source.exists():
                fresh_seed(ROOT / 'build/size-scaling' / f'ramsql_load_t_{size}.sql', source)
            with open(source, 'rb') as data:
                subprocess.run(['psql', '-h', '127.0.0.1', '-p', str(self.port), '-U', 'postgres', '-d', 'ramsql',
                                '-q', '-v', 'ON_ERROR_STOP=1'], stdin=data, check=True, stdout=subprocess.DEVNULL)
            print(f'  {name}: loaded t_{size} in {time.monotonic() - started:.1f} s', flush=True)

    def stop(self):
        self.child.terminate()
        try:
            self.child.wait(30)
        except subprocess.TimeoutExpired:
            self.child.kill()
        self.log.close()


CPUS = '0-3'


def pinned(argv):
    # CI runners have 4 vCPUs shared by RAMSQL and the dbMeter JVM; RAMSQL's --reactor-cpu-locality needs exactly
    # one CPU per worker. Pin server and client to the same CPUs to keep that shape.
    return ['taskset', '-c', CPUS] + argv


def java():
    return os.environ.get('JAVA') or shutil.which('java') or str(Path.home() / 'jdk21/bin/java')


def dbmeter(server, verb, tail, out=None):
    env = dict(os.environ, RAMSQL_PORT=str(server.port), RAMSQL_LABEL='ramsql')
    argv = [java(), '-Xms32m', '-Xmx256m', '-jar', str(ROOT / 'build/dbmeter.jar'), verb, '--skip-setup',
            '-c', str(ROOT / 'examples/size-scaling/ramsql.properties'), '--set', 'run.databaseLabel=ramsql'] + tail
    if out:
        argv += ['--node', 'local', '--out', str(out)]
    return subprocess.run(pinned(argv), env=env, capture_output=True, text=True)


def check(server, scenarios):
    checks = ','.join(f'{name.rsplit("_", 1)[0]}_{dict(pk="a_pk", filter="b_filter", topn="c_topn", last="d_last")[name.rsplit("_", 1)[1]]}'
                      for name in scenarios)
    result = dbmeter(server, 'check', ['--only', checks])
    if result.returncode != 0:
        raise RuntimeError(f'{server.name}: original checks failed\n{result.stdout[-2000:]}{result.stderr[-2000:]}')


def measure(server, scenario, clients, seconds, warmup, out):
    folder = out / f'{server.name}-{scenario}-{clients}-{time.monotonic_ns()}'
    result = dbmeter(server, 'load', ['--set', f'load.threads={clients}', '--set', f'load.warmup={warmup}s',
                                      '--set', f'load.duration={seconds}s', '--set', 'load.rampUp=1s',
                                      '--only', scenario], out=folder)
    if result.returncode != 0:
        raise RuntimeError(f'{server.name} {scenario}/{clients} failed\n{result.stdout[-2000:]}{result.stderr[-2000:]}')
    raw = json.loads((folder / 'local.json').read_text())
    window = (raw['measuredEnd'] - raw['measuredStart']) / 1000
    stats = raw['scenarios'][scenario]
    if stats['errors']:
        raise RuntimeError(f'{server.name} {scenario}/{clients}: {stats["errors"]} errors')
    return stats['count'] / window


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--baseline', type=Path, required=True, help='the RAMSQL build the targets were measured on')
    ap.add_argument('--candidate', type=Path, help='the build to judge; omit to measure the baseline alone')
    ap.add_argument('--cases', default='filter,pk',
                    help='comma-separated: kinds (pk, filter, topn) or scenario/clients names; "all" for every target')
    ap.add_argument('--sizes', default='100000,1000000')
    ap.add_argument('--seconds', type=int, default=10)
    ap.add_argument('--warmup', type=int, default=3)
    ap.add_argument('--rounds', type=int, default=2, help='alternating baseline/candidate rounds per case')
    ap.add_argument('--workers', type=int, default=4, help='CI runners have 4 vCPUs')
    ap.add_argument('--out', type=Path, help='keep the dbMeter reports here')
    ap.add_argument('--cpus', default=CPUS, help='taskset CPU list for server and client (as many CPUs as --workers)')
    args = ap.parse_args()
    globals()['CPUS'] = args.cpus

    targets = json.loads(TARGETS.read_text())
    sizes = [int(size) for size in args.sizes.split(',')]
    wanted = args.cases.split(',')
    selected = {}
    for key, target in targets['cases'].items():
        if ' ' in key:   # sales and cache-proof targets: not runnable by this loop yet
            continue
        scenario, clients = key.split('/')
        size, kind = scenario[1:].split('_')
        if int(size) in sizes and ('all' in wanted or kind in wanted or key in wanted):
            selected[key] = target
    if not selected:
        sys.exit('No target matches --cases/--sizes')

    out = args.out or Path(tempfile.mkdtemp(prefix='dbmeter-gates-'))
    out.mkdir(parents=True, exist_ok=True)
    scenarios = sorted({key.split('/')[0] for key in selected})
    print(f'targets: {targets["source"]}; reports in {out}', flush=True)
    servers = {}
    try:
        servers['baseline'] = Server('baseline', args.baseline, sizes, args.workers, out)
        if args.candidate:
            servers['candidate'] = Server('candidate', args.candidate, sizes, args.workers, out)
        for server in servers.values():
            check(server, scenarios)
        rows = []
        for key, target in selected.items():
            scenario, clients = key.split('/')
            rates = {name: [] for name in servers}
            for _ in range(args.rounds):
                for name in (('baseline', 'candidate') if args.candidate else ('baseline',)):
                    rates[name].append(measure(servers[name], scenario, int(clients), args.seconds, args.warmup, out))
            print('trials', key, json.dumps({name: [round(rate) for rate in values] for name, values in rates.items()}), flush=True)
            base = statistics.median(rates['baseline'])
            required = 2 * target['fastest_reference_qps'] / target['ramsql_qps']
            if args.candidate:
                speedup = statistics.median(rates['candidate']) / base
                verdict = 'PASS' if speedup >= required else 'BEHIND'
            else:
                speedup, verdict = 1.0, 'PASS' if required <= 1 else 'BEHIND'
            rows.append((key, base, statistics.median(rates.get('candidate') or [base]), speedup, required, verdict))
            print(f'{key:24} baseline {base:12,.1f} q/s  candidate {rows[-1][2]:12,.1f} q/s  '
                  f'x{speedup:6.2f}  needs x{required:6.2f}  {verdict}', flush=True)
        behind = [row[0] for row in rows if row[5] != 'PASS']
        print('\nall selected gates ahead locally' if not behind else '\nbehind: ' + ', '.join(behind))
        (out / 'local-gates.json').write_text(json.dumps(dict(source=targets['source'], rows=[
            dict(case=row[0], baseline_qps=row[1], candidate_qps=row[2], speedup=row[3], required=row[4], verdict=row[5])
            for row in rows]), indent=1))
        sys.exit(1 if behind else 0)
    finally:
        for server in servers.values():
            server.stop()


if __name__ == '__main__':
    main()

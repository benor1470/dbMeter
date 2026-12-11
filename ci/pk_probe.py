#!/usr/bin/env python3
"""pk probe (diagnostic, never evidence): where the CPU goes on the runner for size-scaling's pk lookup.

Runs s<SIZE>_pk at each client count against PostgreSQL (the pinned image, started as the live campaign starts it)
and against RAMSQL with each server variant (the campaign's arguments plus extra flags), unpinned like the campaign.
For every run prints queries per second, server and client CPU microseconds per query, the runner's idle share and
context switches per query, so a variant that only moves CPU between server and client shows as such.

    python3 ci/pk_probe.py --binary BIN [--size 100000] [--clients 1,8] [--seconds 15]
                           [--variant ''] [--variant '--reactor-spin-us 0'] ...

Needs build/dbmeter.jar (build.sh), build/size-scaling (examples/size-scaling/gen.py), psql, docker and java.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ci'))
import local_gates as lg            # noqa: E402
from live_benchmark import VERSIONS  # noqa: E402

TICK = os.sysconf('SC_CLK_TCK')


def proc_cpu(pid):
    try:
        fields = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / TICK
    except OSError:
        return None


def tree(root):
    out = subprocess.run(['pgrep', '-P', str(root)], capture_output=True, text=True).stdout.split()
    return [root] + [pid for child in out for pid in tree(int(child))]


def named(prefix):
    pids = []
    for entry in Path('/proc').iterdir():
        if entry.name.isdigit():
            try:
                if (entry / 'cmdline').read_bytes().split(b'\0')[0].startswith(prefix):
                    pids.append(int(entry.name))
            except OSError:
                pass
    return pids


def machine():
    fields = [int(v) for v in Path('/proc/stat').read_text().split('\n')[0].split()[1:]]
    ctxt = next(int(line.split()[1]) for line in Path('/proc/stat').read_text().splitlines() if line.startswith('ctxt '))
    return sum(fields), fields[3] + fields[4], ctxt


class Tracker:
    """Largest CPU seen per process (threads that exit keep their last reading)."""

    def __init__(self, pids_of):
        self.pids_of, self.seen, self.base = pids_of, {}, {}

    def start(self):
        for pid in self.pids_of():
            value = proc_cpu(pid)
            if value is not None:
                self.base[pid] = value
                self.seen[pid] = value

    def sample(self):
        for pid in self.pids_of():
            value = proc_cpu(pid)
            if value is not None:
                self.seen[pid] = max(value, self.seen.get(pid, 0))

    def used(self):
        return sum(value - self.base.get(pid, 0) for pid, value in self.seen.items())


TRACE_SCRIPT = '''cd /sys/kernel/tracing || cd /sys/kernel/debug/tracing
echo 0 > tracing_on; echo > trace; echo 16384 > buffer_size_kb
echo 1 > events/sched/sched_wakeup/enable; echo 1 > tracing_on; sleep 0.5
echo 0 > tracing_on; echo 0 > events/sched/sched_wakeup/enable; cat trace; echo > trace'''


def wakeups(java_pid):
    """Half a second of sched_wakeup events (ftrace, sudo): for wakeups of dbMeter's load threads, by waker,
    how many landed on the waker's own CPU."""
    try:
        trace = subprocess.run(['sudo', '-n', 'sh', '-c', TRACE_SCRIPT], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    import re
    pattern = re.compile(r'^\s*(.+?)-(\d+)\s+\[(\d+)\].*sched_wakeup: comm=(.*) pid=(\d+) prio=\d+ target_cpu=(\d+)')
    tally = {}
    for line in trace.splitlines():
        match = pattern.match(line)
        if not match or not match.group(4).startswith('dbmeter-worker'):
            continue
        waker = re.sub(r'\d+$', '', match.group(1).strip())[:24]
        same = match.group(3).lstrip('0') == match.group(6).lstrip('0') or (int(match.group(3)) == int(match.group(6)))
        entry = tally.setdefault(waker, [0, 0])
        entry[0 if same else 1] += 1
    result = {waker: dict(same_cpu=v[0], other_cpu=v[1]) for waker, v in sorted(tally.items(), key=lambda kv: -sum(kv[1]))[:6]}
    if not result:
        result['_none'] = dict(lines=len(trace.splitlines()))
    return result


def load(props, env, size, clients, seconds, warmup, out, server_pids, trace=False):
    argv = [lg.java(), '-Xms32m', '-Xmx256m', '-jar', str(ROOT / 'build/dbmeter.jar'), 'load', '--skip-setup',
            '-c', str(props), '--set', f'load.threads={clients}', '--set', f'load.warmup={warmup}s',
            '--set', f'load.duration={seconds}s', '--set', 'load.rampUp=0s', '--only', f's{size}_pk',
            '--node', 'local', '--out', str(out)]
    client = subprocess.Popen(argv, env=env, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    server, java = Tracker(server_pids), Tracker(lambda: tree(client.pid))
    time.sleep(warmup + 0.5)
    server.start(); java.start()
    traced = wakeups(client.pid) if trace else None
    total0, idle0, ctxt0 = machine()
    deadline = time.monotonic() + seconds - 1.0
    while time.monotonic() < deadline and client.poll() is None:
        server.sample(); java.sample()
        time.sleep(0.25)
    total1, idle1, ctxt1 = machine()
    server.sample(); java.sample()
    span = time.monotonic() - (deadline - seconds + 1.0)
    client.wait()
    raw = json.loads((out / 'local.json').read_text())
    stats = raw['scenarios'][f's{size}_pk']
    qps = stats['count'] / ((raw['measuredEnd'] - raw['measuredStart']) / 1000)
    queries = qps * span
    return dict(qps=round(qps), errors=stats['errors'], p99_ms=stats.get('p99', None),
                server_us=round(server.used() * 1e6 / queries, 2), client_us=round(java.used() * 1e6 / queries, 2),
                idle_pct=round(100 * (idle1 - idle0) / max(1, total1 - total0), 1),
                ctxt_per_q=round((ctxt1 - ctxt0) / queries, 2), **(dict(wakeups=traced) if traced is not None else {}))


def ramsql_run(binary, extra, size, clients, seconds, warmup, work, launcher=None):
    port = lg.free_port()
    args = lg.size_scaling_args(port, len(os.sched_getaffinity(0)))
    extra = shlex.split(extra)
    if '--kernel' in extra:
        # The in-kernel pk path: the launcher's BPF programs answer repeated pk reads from RAMSQL's table map.
        from canonical_lookup import attachment
        extra.remove('--kernel')
        both = args + extra
        capacity = [value for flag in ('--workers', '--max-clients', '--table-rows', '--table-versions', '--work-rows',
                                       '--result-rows', '--experimental-table-map-row-bytes') if flag in both
                    for value in both[both.index(flag):both.index(flag) + 2]]
        planned = json.loads(subprocess.check_output([str(binary), '--capabilities', *capacity], text=True, timeout=30))
        size_bytes = planned.get('experimental_table_map_bytes')
        if launcher is None or type(size_bytes) is not int:
            raise RuntimeError('--kernel needs --launcher and a RAMSQL that reports experimental_table_map_bytes')
        with attachment(launcher, port, size_bytes, work / f'kernel-{port}.log', pinned=False) as (fds, observed):
            arena, flows = fds
            result = ramsql_serve(binary, args, extra + ['--experimental-table-map-fd', str(arena),
                                                         '--experimental-flow-map-fd', str(flows)],
                                  size, clients, seconds, warmup, work, fds=fds)
        result.update(direct_replies=observed.get('direct_replies'), direct_sockets=observed.get('direct_sockets'))
        return result
    return ramsql_serve(binary, args, extra, size, clients, seconds, warmup, work)


def ramsql_serve(binary, args, extra, size, clients, seconds, warmup, work, fds=()):
    port = int(args[args.index('--port') + 1])
    if '--workers' in extra:
        index = args.index('--workers')
        del args[index:index + 2]
        if '--no-locality' in extra:
            args.remove('--reactor-cpu-locality')
    prefix = ['chrt', '--idle', '0'] if '--sched-idle' in extra else []
    extra = [flag for flag in extra if flag not in ('--no-locality', '--sched-idle')]
    server = subprocess.Popen(prefix + [str(binary)] + args + extra, stdout=open(work / 'ramsql.log', 'a'),
                              stderr=subprocess.STDOUT, pass_fds=fds)
    try:
        lg.wait_port(port, server)
        seed = work / f'seed-{size}.sql'
        if not seed.exists():
            lg.fresh_seed(ROOT / 'build/size-scaling' / f'ramsql_load_t_{size}.sql', seed)
        with open(seed, 'rb') as data:
            subprocess.run(['psql', '-h', '127.0.0.1', '-p', str(port), '-U', 'postgres', '-d', 'ramsql', '-q',
                            '-v', 'ON_ERROR_STOP=1'], stdin=data, check=True, stdout=subprocess.DEVNULL)
        env = dict(os.environ, RAMSQL_PORT=str(port), RAMSQL_LABEL='ramsql')
        return load(ROOT / 'examples/size-scaling/ramsql.properties', env, size, clients, seconds, warmup,
                    Path(tempfile.mkdtemp(dir=work)), lambda: [server.pid], trace=clients == 1)
    finally:
        server.terminate()
        server.wait(30)


def postgres_run(size, clients, seconds, warmup, work):
    port = lg.free_port()
    name = f'pkprobe-{port}'
    subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'host', '-e', 'POSTGRES_HOST_AUTH_METHOD=trust',
                    '-e', f'PGPORT={port}', VERSIONS['postgres_image'], 'postgres', '-c', f'port={port}',
                    '-c', 'listen_addresses=127.0.0.1'], check=True, stdout=subprocess.DEVNULL)
    try:
        for _ in range(600):
            if subprocess.run(['docker', 'exec', name, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                break
            time.sleep(0.1)
        psql = ['psql', '-h', '127.0.0.1', '-p', str(port), '-U', 'postgres', '-d', 'postgres', '-q', '-v', 'ON_ERROR_STOP=1']
        subprocess.run(psql + ['-f', str(ROOT / 'examples/size-scaling/sql/pg_schema.sql')], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(psql + ['-c', 'VACUUM ANALYZE'], check=True, stdout=subprocess.DEVNULL)
        env = dict(os.environ, PGHOST='127.0.0.1', PGPORT=str(port), PGDATABASE='postgres')
        return load(ROOT / 'examples/size-scaling/pg.properties', env, size, clients, seconds, warmup,
                    Path(tempfile.mkdtemp(dir=work)), lambda: named(b'postgres'))
    finally:
        subprocess.run(['docker', 'rm', '-f', name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--binary', type=Path, required=True)
    ap.add_argument('--size', type=int, default=100000)
    ap.add_argument('--clients', default='1,8')
    ap.add_argument('--seconds', type=int, default=15)
    ap.add_argument('--warmup', type=int, default=3)
    ap.add_argument('--variant', action='append', help="extra RAMSQL flags; '' is the campaign's arguments")
    ap.add_argument('--launcher', type=Path, help="pg-local-launcher for the '--kernel' variant (needs sudo)")
    ap.add_argument('--skip-postgres', action='store_true', help='RAMSQL variants only')
    ap.add_argument('--out', type=Path, default=ROOT / 'reports/pk-probe')
    args = ap.parse_args()
    variants = args.variant if args.variant else ['']
    args.out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='pk-probe-'))
    rows = []
    for clients in map(int, args.clients.split(',')):
        plan = [('ramsql', v) for v in variants]
        if not args.skip_postgres:
            plan = [('postgres', None)] + plan + [('postgres', None)]
        for engine, variant in plan:
            if engine == 'postgres':
                result = postgres_run(args.size, clients, args.seconds, args.warmup, work)
            else:
                result = ramsql_run(args.binary, variant, args.size, clients, args.seconds, args.warmup, work, args.launcher)
            row = dict(engine=engine if variant is None else f'ramsql {variant}'.strip(), clients=clients, **result)
            rows.append(row)
            print(json.dumps(row), flush=True)
    import re
    model = sorted(set(re.findall(r'model name\s*:\s*(.*)', Path('/proc/cpuinfo').read_text())))
    (args.out / 'pk-probe.json').write_text(json.dumps(dict(cpus=len(os.sched_getaffinity(0)), cpu_model=model, rows=rows), indent=1))
    import resource
    nice = resource.getrlimit(resource.RLIMIT_NICE)
    topology = subprocess.run(['lscpu', '-p=CPU,CORE,SOCKET'], capture_output=True, text=True).stdout
    cores = sorted({line.split(',')[1] for line in topology.splitlines() if line and not line.startswith('#')})
    kernel = subprocess.run(['uname', '-r'], capture_output=True, text=True).stdout.strip()
    features = subprocess.run(['sudo', '-n', 'cat', '/sys/kernel/debug/sched/features'], capture_output=True, text=True).stdout.strip()
    wakes = [f"- {r['engine']} ({r['clients']}): {json.dumps(r['wakeups'])}" for r in rows if r.get('wakeups')]
    lines = [f"Kernel {kernel}; sched features: {features}", ''] + wakes + ['', f"CPU: {', '.join(model)} ({len(os.sched_getaffinity(0))} CPUs on {len(cores)} cores), RLIMIT_NICE {nice}", '','| engine | clients | q/s | server µs/q | client µs/q | idle % | ctx/q |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    lines += [f"| {r['engine']} | {r['clients']} | {r['qps']:,} | {r['server_us']} | {r['client_us']} | {r['idle_pct']} | {r['ctxt_per_q']} |" for r in rows]
    lines += [f"- {r['engine']} ({r['clients']}): {r['direct_replies']} kernel replies on {r['direct_sockets']} sockets, {r['errors']} errors"
              for r in rows if 'direct_replies' in r]
    (args.out / 'pk-probe.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()

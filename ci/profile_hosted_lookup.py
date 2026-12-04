"""Measure process CPU cost for the original hosted 100K lookup."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from bootstrap import RUNTIME
from live_benchmark import Campaign, ROOT
from loopback_transport import membership
from qualify_receive_cpu_loopback import LoopbackCampaign


def server_snapshot(pid, container):
    if container:
        cgroup = Path('/sys/fs/cgroup') / membership(pid).lstrip('/') / 'cpu.stat'
        stats = dict(row.split() for row in cgroup.read_text().splitlines())
        return {name.removesuffix('_usec'): int(stats[name]) / 1e6 for name in ('user_usec', 'system_usec')}
    process = Path('/proc') / str(pid)
    clocks = os.sysconf('SC_CLK_TCK')
    fields = (process / 'stat').read_text().rsplit(')', 1)[1].split()
    per_cpu = {}
    for task in (process / 'task').iterdir():
        try:
            allowed = os.sched_getaffinity(int(task.name))
            if len(allowed) != 1:
                continue
            counters = (task / 'stat').read_text().rsplit(')', 1)[1].split()
        except (FileNotFoundError, ProcessLookupError):
            continue
        cpu = str(next(iter(allowed)))
        per_cpu[cpu] = per_cpu.get(cpu, 0) + (int(counters[11]) + int(counters[12])) / clocks
    return dict(user=int(fields[11]) / clocks, system=int(fields[12]) / clocks, pinned_cpu_seconds=per_cpu)


class ProfileCampaign(LoopbackCampaign):
    def __init__(self):
        self.server = None
        self.native = False
        super().__init__(RUNTIME / 'loopback/tcp-loopback-probe', 'size-scaling', 'qualification', 100000, 8)
        self.report['diagnostic_only'] = True
        self.report['process_profiles'] = []

    @contextmanager
    def running(self, engine):
        launch = super().running(engine)
        if self.native and engine == 'ramsql':
            launch = Campaign.running(self, engine)
        with launch as child:
            self.server = engine, child.pid if child else int(subprocess.check_output([
                'docker', 'inspect', '--format={{.State.Pid}}', self.container], text=True))
            try:
                yield child
            finally:
                self.server = None

    def command(self, name, argv, *, stdin=None, timeout=600, env=None):
        if not name.endswith('-s100000_pk-8'):
            return super().command(name, argv, stdin=stdin, timeout=timeout, env=env)
        engine, pid = self.server
        before = server_snapshot(pid, engine == 'postgres')
        output = self.out / f'{name}-jdbc-time.txt'
        perf = shutil.which('perf')
        sample = self.out / f'{name}-perf.data'
        perf_log = self.out / f'{name}-perf.log'
        with perf_log.open('wb') as log:
            profiler = None
            if perf and engine == 'ramsql':
                profiler = subprocess.Popen(['sudo', '-n', perf, 'record', '--call-graph', 'fp', '-F', '99',
                                             '-e', 'cpu-clock', '-p', str(pid), '-o', str(sample), '--', 'sleep', '58'],
                                            stdout=log, stderr=log)
            try:
                wrapped = ['/usr/bin/time', '-v', '-o', str(output), *argv]
                code = super().command(name, wrapped, stdin=stdin, timeout=timeout, env=env)
                after = server_snapshot(pid, engine == 'postgres')
            finally:
                if profiler is not None:
                    profiler.wait(timeout=65)
        if profiler is not None and profiler.returncode == 0:
            with (self.out / f'{name}-perf.txt').open('wb') as report, perf_log.open('ab') as log:
                subprocess.run(['sudo', '-n', perf, 'report', '--stdio', '--no-children', '--percent-limit', '1.0',
                                '-i', str(sample)], stdout=report, stderr=log, check=False)
        user = after['user'] - before['user']
        system = after['system'] - before['system']
        pinned = {cpu: total - before.get('pinned_cpu_seconds', {}).get(cpu, 0)
                  for cpu, total in after.get('pinned_cpu_seconds', {}).items()}
        self.report['process_profiles'].append(dict(name=name, engine=engine, native_tcp=self.native or engine == 'postgres',
                                                    server_user_seconds=user, server_system_seconds=system,
                                                    server_pinned_cpu_seconds=pinned, jdbc_time=output.name))
        self.save()
        return code

    def run(self):
        if self.command('original-generator', [sys.executable, '-I', str(self.folder / 'gen.py')]):
            raise RuntimeError('Original generator failed')
        self.setup()
        if not all(self.report['checks'].values()):
            raise RuntimeError('Original correctness checks failed')
        self.run_engine_trial('ramsql', 0)
        self.run_engine_trial('postgres', 0)
        self.native = True
        self.run_engine_trial('ramsql', 1)
        if any(run['returncode'] != 0 or run['report'] is None for run in self.report['runs']):
            raise RuntimeError('A profiling workload did not complete')
        self.report['completed'] = True
        self.save()
        print(json.dumps(self.report['process_profiles'], indent=2))


if __name__ == '__main__':
    ProfileCampaign().run()

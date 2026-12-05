"""Run a local benchmark in Linux or WSL, with disk-backed progress and cancellation."""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ci'))
from bootstrap import RUNTIME, VERSIONS, digest, download, install_release
from live_benchmark import wait_port
from production_benchmark import ENGINES, POLICIES, WORKLOADS, ProductionCampaign, clients_from


class Cancelled(Exception):
    pass


class Progress:
    def __init__(self, folder, plan):
        self.folder = folder
        self.state = dict(plan, status='running', stage='Checking local dependencies', started=time.time(), finished_windows=0)
        self.update()

    def update(self, **fields):
        self.state.update(fields)
        path = self.folder / 'worker-status.tmp'
        path.write_text(json.dumps(self.state), encoding='utf-8')
        path.replace(self.folder / 'status.json')

    def check(self):
        if (self.folder / 'stop').exists():
            raise Cancelled()

    def command(self, name, argv, *, cwd=ROOT, stdin=None, timeout=600, log_folder=None):
        self.check()
        log_path = (log_folder or self.folder) / f'{name}.log'
        self.update(stage=name.replace('-', ' '), log=log_path.relative_to(self.folder).as_posix())
        end = time.monotonic() + timeout
        with log_path.open('wb') as log, subprocess.Popen(list(map(str, argv)), cwd=cwd, stdin=stdin,
                stdout=log, stderr=subprocess.STDOUT, start_new_session=True) as child:
            while True:
                try:
                    self.check()
                    return child.wait(timeout=.25)
                except subprocess.TimeoutExpired:
                    if time.monotonic() < end:
                        continue
                    self.stop_group(child)
                    raise RuntimeError(f'{name} timed out. See its log.')
                except Cancelled:
                    self.stop_group(child)
                    raise

    @staticmethod
    def stop_group(child):
        if child.poll() is None:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(child.pid, signal.SIGKILL)
                child.wait()


def capture(*command):
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT, timeout=20).strip()


def prepare(progress, with_irdb, driver):
    if os.geteuid() == 0 or os.uname().machine != 'x86_64':
        raise ValueError('Local runs require a regular user on x86-64 Linux or WSL2.')
    if not all(shutil.which(name) for name in ('java', 'javac', 'jar', 'pg_config')):
        raise ValueError('Install a JDK and the PostgreSQL server tools in the local Linux or WSL environment.')
    pg = Path(capture('pg_config', '--bindir'))
    if not all((pg / name).is_file() for name in ('initdb', 'pg_ctl', 'psql', 'postgres')):
        raise ValueError('pg_config must identify an installed PostgreSQL server.')
    dependencies = dict(postgres=capture(pg / 'postgres', '--version'), java=capture('java', '-version'))
    drivers = ROOT / 'drivers'
    drivers.mkdir(exist_ok=True)
    if with_irdb:
        source = driver or drivers / 'jirdb-2025-02-02.jar'
        if not source.is_file() or digest(source) != VERSIONS['irdb_jdbc_sha256']:
            raise ValueError('Provide the pinned jirdb-2025-02-02.jar in drivers/ or use --irdb-driver.')
        if not shutil.which('dotnet'):
            raise ValueError('Install the .NET 10 runtime in Linux or WSL to include IRDB.')
        dependencies['dotnet'] = capture('dotnet', '--list-runtimes')
        if not re.search(r'^Microsoft\.NETCore\.App 10\.', dependencies['dotnet'], re.MULTILINE):
            raise ValueError('IRDB requires the .NET 10 runtime.')
        target = drivers / 'jirdb-2025-02-02.jar'
        if target.resolve() != source.resolve():
            shutil.copyfile(source, target)
        progress.update(stage='Preparing IRDB server and JDBC driver')
        download(VERSIONS['fastutil'], drivers / 'fastutil-8.5.15.jar')
        archive = download(VERSIONS['irdb'], RUNTIME / 'irdb.zip')
        destination = (RUNTIME / 'irdb').resolve()
        with zipfile.ZipFile(archive) as contents:
            if any(not (destination / member.filename).resolve().is_relative_to(destination) for member in contents.infolist()):
                raise ValueError('Unsafe IRDB server archive path')
            contents.extractall(destination)
        dependencies['irdb_driver_sha256'] = digest(target)
    progress.check()
    progress.update(stage='Installing the verified RamSQL release')
    install_release(VERSIONS['ramsql'], RUNTIME)
    download(VERSIONS['postgres_jdbc'], drivers / 'postgresql-42.7.4.jar')
    build = ROOT / 'build.sh'
    if progress.command('build-jdbc-harness', ['sh', '-c', build.read_text(encoding='utf-8'), build]):
        raise RuntimeError('Could not build the JDBC harness. See its build log.')
    return pg, dependencies


class LocalCampaign(ProductionCampaign):
    def __init__(self, plan, progress, local):
        self.progress = progress
        super().__init__(plan['workload'], plan['profile'], plan['clients'], local=local)

    def save(self):
        super().save()
        self.progress.update(finished_windows=len(self.report.get('observations', [])))

    def command(self, name, argv, *, stdin=None, timeout=600):
        self.report['commands'].append(dict(name=name, argv=list(map(str, argv))))
        self.save()
        return self.progress.command(name, argv, stdin=stdin, timeout=timeout, log_folder=self.out)

    @contextlib.contextmanager
    def running(self, engine):
        self.progress.check()
        if engine != 'postgres':
            with super().running(engine):
                yield
            return
        pg = self.local['postgres_bin']
        data = self.work / 'postgres'
        if not (data / 'PG_VERSION').exists():
            if self.command('postgres-initdb', [pg / 'initdb', '-D', data, '-U', 'postgres', '-A', 'trust',
                                                '--locale=C', '-E', 'UTF8']):
                raise RuntimeError('PostgreSQL initdb failed. See the initdb log.')
        try:
            if self.command('postgres-start', [pg / 'pg_ctl', '-D', data, '-w', '-t', '30',
                            '-l', self.out / 'postgres-server.log', '-o',
                            f'-p {self.port[engine]} -h 127.0.0.1 -c unix_socket_directories=', 'start'], timeout=40):
                raise RuntimeError('PostgreSQL could not start. See the server log.')
            wait_port(self.port[engine])
            yield
        finally:
            if (data / 'postmaster.pid').exists():
                subprocess.run([pg / 'pg_ctl', '-D', data, '-w', '-t', '30', '-m', 'fast', 'stop'],
                               timeout=40, stdout=subprocess.DEVNULL, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id')
    parser.add_argument('workload', choices=WORKLOADS)
    parser.add_argument('profile', choices=POLICIES)
    parser.add_argument('clients', type=clients_from)
    parser.add_argument('--irdb', action='store_true')
    parser.add_argument('--irdb-driver', type=Path)
    parser.add_argument('--revision', default='unavailable')
    parser.add_argument('--dirty', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{12}', args.id) or not re.fullmatch(r'[a-f0-9]{40}|unavailable', args.revision):
        parser.error('Invalid local run ID or checkout revision')
    with_irdb = args.irdb and 'irdb' in WORKLOADS[args.workload]['engines']
    folder = ROOT / 'reports/local' / args.id
    folder.mkdir(parents=True, exist_ok=True)
    engine_count = len(ENGINES) if with_irdb else len(ENGINES) - 1
    progress = Progress(folder, dict(id=args.id, workload=args.workload, profile=args.profile, clients=args.clients,
                                     total_windows=POLICIES[args.profile]['trials'] * engine_count * len(args.clients)))
    cache = Path.home() / '.cache/dbmeter-local'
    cache.mkdir(parents=True, exist_ok=True)
    try:
        with (cache / 'benchmark.lock').open('a') as active:
            try:
                fcntl.flock(active, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError('A local benchmark is already running.') from error
            progress.check()
            pg, dependencies = prepare(progress, with_irdb, args.irdb_driver)
            campaign = LocalCampaign(progress.state, progress, dict(id=args.id, irdb=with_irdb,
                work=cache / args.id, postgres_bin=pg, dependencies=dependencies, revision=args.revision, dirty=args.dirty))
            try:
                campaign.run()
            finally:
                complete = campaign.publish()
        progress.update(status='success' if complete else 'incomplete', stage='Local benchmark complete')
    except Cancelled:
        progress.update(status='cancelled', stage='Local benchmark stopped')
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        progress.update(status='failed', stage=str(error))
    return 0 if progress.state['status'] in ('success', 'cancelled') else 1


if __name__ == '__main__':
    sys.exit(main())

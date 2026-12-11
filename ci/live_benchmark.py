"""Orchestrate real engines around unchanged dbMeter JDBC code and workloads."""
import argparse
import contextlib
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import socket
import subprocess
import sys
import time
import uuid

from bootstrap import ROOT, RUNTIME, SIZE_PARTITIONS, QUERY_KINDS, VERSIONS, digest, source_read_cache_bytes
from runner import actions_context, host_snapshot

ENGINES = ('ramsql', 'postgres', 'irdb')
# The references' timed trials are reused from the benchmark-results branch while nothing that can change them
# changed (see Campaign.reference_key); their correctness checks still run every time. BENCHMARK_RESULTS names a
# checkout of that branch, BENCHMARK_RERUN=true measures every engine anyway.
REFERENCES = ('postgres', 'irdb')
SIZES = (100, 512, 1000, 10000, 100000, 1000000)
TABLES = ('regions', 'stores', 'categories', 'products', 'customers', 'sales')
PROFILES = {'smoke': dict(trials=1, warmup='2s', duration='3s', ramp='1s'),
            'qualification': dict(trials=3, warmup='15s', duration='60s', ramp='5s')}

# Normalized input manifest from reviewer revision b7d17917646d84d89afd211f7d2b8c5b6bd98679.
ORIGINAL_INPUTS_SHA256 = 'f0183c16adad040ab27379e289770167aaa3debb1bf20e893449c7b83df6e199'


def read_cache_admission(request, capacity):
    if not isinstance(capacity, dict):
        raise ValueError('RAMSQL cache capacity probe is missing')
    fields = ('read_cache_bytes', 'read_cache_region_bytes', 'read_cache_entries', 'read_cache_rows_per_entry')
    observed = {name: capacity.get(name) for name in fields}
    if (capacity.get('startup_fits') is not True
            or not all(type(value) is int and value > 0 for value in observed.values())
            or not observed['read_cache_bytes'] <= min(request, observed['read_cache_region_bytes'])):
        raise ValueError('RAMSQL did not admit the pinned read cache request')
    return dict(requested_bytes=request, **observed)


def ramsql_banks(suite, table_slots):
    if suite == 'size-scaling':
        rows = list(SIZES)
    else:
        rows = [5, 200, 20, 1000, 50000, 1000000 if suite == 'sales-subset' else 5000000]
    if type(table_slots) is not int or table_slots < len(rows):
        raise ValueError('RAMSQL has fewer compiled table slots than the original dataset')
    rows.extend([1] * (table_slots - len(rows)))
    versions = [max(2, count * 2) for count in rows]
    if suite == 'sales-full':
        versions[5] = rows[5] + 65536
    return rows, versions


def integral_bank_words(spec, suite, table_slots):
    configured = spec.get('integral_bank_words', {}).get(suite)
    if configured is None:
        return None
    if (not isinstance(configured, list) or len(configured) != table_slots or
            any(type(words) is not int or not 0 <= words <= 0xFFFFFFFF for words in configured)):
        raise ValueError('RAMSQL requires one nonnegative integral stride per table slot')
    return configured


def irdb_index_tables(suite):
    if suite == 'size-scaling':
        return {f't_{size}': size for size in SIZES}
    if suite not in ('sales-subset', 'sales-full'):
        raise ValueError('Unknown original suite')
    return dict(zip(TABLES, (5, 200, 20, 1000, 50000,
                            1000000 if suite == 'sales-subset' else 5000000)))


def irdb_settings():
    enabled = VERSIONS['irdb'].get('subquery_cache', True)
    if type(enabled) is not bool:
        raise ValueError('IRDB subquery cache policy must be boolean')
    return f'nocache={str(not enabled).lower()}\nLogAll=false\n'


def campaign_scope(suite, size_partition=None, query_kind=None):
    if size_partition is None:
        if query_kind is not None:
            raise ValueError('A query-kind partition requires a size partition')
        return suite
    if suite != 'size-scaling' or type(size_partition) is not int or size_partition not in SIZE_PARTITIONS:
        raise ValueError('Invalid size-scaling partition')
    if query_kind is None:
        return f'{suite}-{size_partition}'
    if query_kind not in QUERY_KINDS:
        raise ValueError('Invalid size-scaling query kind')
    return f'{suite}-{size_partition}-{query_kind}'


def cases(suite, size_partition=None, query_kind=None):
    campaign_scope(suite, size_partition, query_kind)
    if suite == 'size-scaling':
        sizes = SIZE_PARTITIONS if size_partition is None else (size_partition,)
        kinds = QUERY_KINDS if query_kind is None else (query_kind,)
        return [(f's{size}_{kind}', clients) for size in sizes
                for kind in kinds for clients in (1, 8)]
    return [('mixed', clients) for clients in (1, 8)]


def focused_lookup_case(suite, profile, size_partition, clients):
    if (suite != 'size-scaling' or profile != 'qualification' or
            size_partition not in SIZE_PARTITIONS or clients not in (1, 8)):
        raise ValueError('Focused lookup requires an original size partition and qualification timing')
    return f's{size_partition}_pk', clients


def free_port():
    with socket.socket() as connection:
        connection.bind(('127.0.0.1', 0))
        return connection.getsockname()[1]


def wait_port(port, child=None):
    until = time.monotonic() + 60
    while time.monotonic() < until:
        with socket.socket() as connection:
            connection.settimeout(.2)
            if connection.connect_ex(('127.0.0.1', port)) == 0:
                return
        if child is not None and child.poll() is not None:
            raise RuntimeError('Owned database process exited before accepting connections')
        time.sleep(.1)
    raise TimeoutError('Owned database did not become ready')


def check_original_inputs(hashes):
    if not isinstance(hashes, dict) or not hashes:
        raise ValueError('Original input integrity manifest missing')
    data = json.dumps(hashes, sort_keys=True, separators=(',', ':')).encode('ascii')
    if hashlib.sha256(data).hexdigest() != ORIGINAL_INPUTS_SHA256:
        raise ValueError('Input manifest differs from the original reviewer files')


def original_inputs():
    # New CI files do not alter the reviewer's Java/SQL/expected input files.
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().strip('\0').split('\0')
    hashes = {}
    for name in names:
        if not (name.startswith(('src/', 'irdb-jdbc/', 'examples/')) or name in ('build.sh', 'build.ps1')):
            continue
        actual = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        expected = subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=ROOT).replace(b'\r\n', b'\n')
        if actual != expected:
            raise ValueError('Original input was modified: ' + name)
        hashes[name] = hashlib.sha256(actual).hexdigest()
    check_original_inputs(hashes)
    return hashes


def overlay(original, output, updates):
    lines = []
    for line in original.read_text().splitlines():
        if '=' not in line or line.lstrip().startswith('#'):
            lines.append(line)
            continue
        key, value = line.split('=', 1)
        if key in updates:
            value = updates.pop(key)
        elif key.endswith(('.file', '.expect.csv')):
            value = (original.parent / value).resolve().as_posix()
        lines.append(key + '=' + value)
    lines += [key + '=' + value for key, value in updates.items()]
    output.write_text('\n'.join(lines) + '\n')
    return output


def fresh_seed(original, target):
    """Only omit unconditional DROP preludes for a provably fresh server.

    Original examples intentionally continue after these missing-table errors.
    Every CREATE/INSERT remains byte-for-byte and ON_ERROR_STOP stays enabled.
    """
    allowed = set(TABLES) | {f't_{size}' for size in SIZES}
    omitted, preamble = [], True
    with original.open('rb') as source, target.open('wb') as output:
        for line in source:
            match = re.fullmatch(rb'DROP TABLE ([a-z_0-9]+);\s*', line)
            if match:
                table = match[1].decode('ascii')
                if not preamble or table not in allowed:
                    raise ValueError('Unexpected DROP outside the known fresh-dataset prelude')
                omitted.append(table)
                continue
            if line.strip() and not line.lstrip().startswith(b'--'):
                preamble = False
            output.write(line)
    return omitted


class Campaign:
    def __init__(self, suite, profile, size_partition=None, *, query_kind=None, artifact_scope=None, local=None):
        revision = local['revision'] if local else subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        ci_context = None if local else actions_context(revision)
        self.suite, self.profile = suite, profile
        self.policy = PROFILES[profile]
        self.cases = cases(suite, size_partition, query_kind)
        scope = campaign_scope(suite, size_partition, query_kind)
        self.out = ROOT / 'reports' / (artifact_scope or f'live/{scope}')
        self.out.mkdir(parents=True, exist_ok=False)
        self.work = local['work'] if local else RUNTIME / (artifact_scope or scope)
        self.work.mkdir(parents=True, exist_ok=False)
        self.port = {}
        for engine in ENGINES:
            port = free_port()
            while port in self.port.values():
                port = free_port()
            self.port[engine] = port
        self.container = 'dbmeter-' + uuid.uuid4().hex[:12]
        self.pg_created = False
        binary_root = RUNTIME if local else RUNTIME / 'downloaded-ramsql'
        self.binary = binary_root / 'ramsql/bin/ramsql'
        self.binary.chmod(0o755)
        self.ram_provenance = json.loads((binary_root / 'ramsql-provenance.json').read_text())
        if digest(self.binary) != self.ram_provenance['binary_sha256']:
            raise ValueError('Downloaded RAMSQL artifact changed')
        self.ramsql_source = self.ram_provenance['source']
        self.folder = ROOT / 'examples' / {'size-scaling': 'size-scaling', 'sales-subset': 'sales-agg-subset', 'sales-full': 'sales-agg'}[suite]
        self.configs = {}
        self.data_files = []
        self.report = dict(schema=1, suite=suite, profile=profile, policy=self.policy, size_partition=size_partition,
                           **({'query_kind': query_kind} if query_kind is not None else {}),
                           expected_cases=[f'{name}/{clients}' for name, clients in self.cases],
                           input_revision=revision, ci=ci_context,
                           environment=dict(platform=platform.platform(), logical_cpus=os.cpu_count(),
                                            memory_total_bytes=os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES'),
                                            runner=host_snapshot()),
                           ramsql=self.ram_provenance, dependencies=local['dependencies'] if local else json.loads((RUNTIME / 'dependencies.json').read_text()),
                           scope='memory-resident read-only JDBC workloads; not durable-commit or 100M-row qualification',
                           checks={}, runs=[], gaps=[], commands=[])
        self.save()

    def save(self):
        (self.out / 'campaign.json').write_text(json.dumps(self.report, indent=2) + '\n')

    def reference_key(self, engine):
        """Hash of everything that can change a reference's timed trials: its pins and settings, the frozen
        reviewer inputs (dbMeter, adapter, workloads), this harness, the cases and policy, and the runner class.
        A new RAMSQL build changes none of it."""
        pins = (dict(image=VERSIONS['postgres_image'], jdbc=VERSIONS['postgres_jdbc']) if engine == 'postgres' else
                dict(server=VERSIONS['irdb'], jdbc=VERSIONS['irdb_jdbc_sha256'], fastutil=VERSIONS['fastutil'],
                     settings=irdb_settings(), indexes=irdb_index_tables(self.suite)))
        harness = hashlib.sha256((ROOT / 'ci/live_benchmark.py').read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        memory = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30
        parts = dict(engine=engine, pins=pins, original_inputs=ORIGINAL_INPUTS_SHA256, harness=harness,
                     suite=self.suite, profile=self.profile, policy=self.policy, cases=[list(c) for c in self.cases],
                     size_partition=self.report.get('size_partition'), query_kind=self.report.get('query_kind'),
                     runner=dict(label=os.environ.get('RUNNER_CLASS', 'local'), cpus=os.cpu_count(),
                                 memory_gb=2 ** round(__import__('math').log2(memory))))
        text = json.dumps(parts, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(text.encode()).hexdigest(), parts

    def reference_path(self, engine):
        results = os.environ.get('BENCHMARK_RESULTS')
        return Path(results) / 'live' / engine / f'{self.reference_key(engine)[0]}.json' if results else None

    def reuse_references(self):
        """Put stored timed trials of unchanged references into this campaign. Returns the reused engines."""
        reused = []
        if os.environ.get('BENCHMARK_RERUN') == 'true':
            return reused
        expected = {(t + 1, f'{s}/{c}') for t in range(self.policy['trials']) for s, c in self.cases}
        for engine in REFERENCES:
            path = self.reference_path(engine)
            if not path or not path.exists():
                continue
            record = json.loads(path.read_text())
            if {(run['trial'], run['case']) for run in record['runs']} != expected:
                continue
            for run in record['runs']:
                scenario, clients = run['case'].split('/')
                name = f'{engine}-trial{run["trial"]}-{scenario}-{clients}'
                (self.out / name).mkdir(parents=True, exist_ok=True)
                (self.out / name / 'local.json').write_text(json.dumps(run['raw']))
                self.report['runs'].append(dict(engine=engine, trial=run['trial'], case=run['case'], returncode=0,
                                                report=f'{name}/local.json', reused_from=record['run_url']))
            self.report.setdefault('reused_references', {})[engine] = dict(
                run_url=record['run_url'], key=record['key'], recorded=record['recorded'])
            reused.append(engine)
        self.save()
        return reused

    def store_references(self, measured):
        """Keep each freshly measured reference whose every timed trial passes the evidence checks."""
        results = os.environ.get('BENCHMARK_RESULTS')
        if not results:
            return
        from evidence import read_run   # evidence imports this module
        for engine in measured:
            runs = [run for run in self.report['runs'] if run['engine'] == engine]
            try:
                # A reference trial with its own SQL errors is noted, never stored for reuse.
                if any(read_run(self.out, self.report, run)['errors'] for run in runs):
                    continue
            except (KeyError, ValueError, OSError, TypeError):
                continue
            key, parts = self.reference_key(engine)
            ci = self.report.get('ci') or {}
            record = dict(engine=engine, key=key, key_parts=parts, run_url=ci.get('run_url', 'local'),
                          recorded=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                          runs=[dict(trial=run['trial'], case=run['case'],
                                     raw=json.loads((self.out / run['report']).read_text())) for run in runs])
            path = self.reference_path(engine)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(record, separators=(',', ':')) + '\n')

    def command(self, name, argv, *, stdin=None, timeout=600, env=None):
        self.report['commands'].append(dict(name=name, argv=list(map(str, argv))))
        self.save()
        with (self.out / (name + '.log')).open('wb') as log:
            result = subprocess.run(list(map(str, argv)), cwd=ROOT, stdin=stdin, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=timeout, env=env)
        return result.returncode

    def java(self, verb, engine, tail=()):
        selected = []
        if verb == 'check' and self.suite == 'size-scaling' and engine != 'postgres':
            selected = ['--only', ','.join(f's{n}_{kind}' for n in SIZES for kind in ('a_pk', 'b_filter', 'c_topn', 'd_last'))]
        return ['java', '-Xms32m', '-Xmx256m', '-jar', str(ROOT / 'build/dbmeter.jar'), verb,
                '--skip-setup', '-c', str(self.configs[engine]), '--set', 'run.databaseLabel=' + engine,
                *selected, *tail]

    @contextlib.contextmanager
    def running(self, engine):
        if engine == 'postgres':
            if not self.pg_created:
                subprocess.run(['docker', 'create', '--name', self.container,
                                '--network', 'host', '-e', 'POSTGRES_HOST_AUTH_METHOD=trust',
                                '-e', f'PGPORT={self.port[engine]}', VERSIONS['postgres_image'],
                                'postgres', '-c', f'port={self.port[engine]}', '-c', 'listen_addresses=127.0.0.1'],
                               check=True, stdout=subprocess.DEVNULL)
                self.pg_created = True
            subprocess.run(['docker', 'start', self.container], check=True, stdout=subprocess.DEVNULL)
            try:
                wait_port(self.port[engine])
                # A listening socket can precede the final PostgreSQL startup.
                # Bootstrap's temporary postmaster accepts Unix sockets only.
                # Require TCP, matching JDBC, before declaring the engine ready.
                for attempt in range(600):
                    if subprocess.run(['docker', 'exec', self.container, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                        break
                    time.sleep(.1)
                else:
                    raise RuntimeError('PostgreSQL did not finish initialization')
                yield
            finally:
                with (self.out / 'postgres-server.log').open('ab') as log:
                    subprocess.run(['docker', 'logs', self.container], stdout=log, stderr=subprocess.STDOUT, check=True)
                subprocess.run(['docker', 'stop', '-t', '30', self.container], check=True, stdout=subprocess.DEVNULL)
        else:
            canonical = contextlib.nullcontext(None)
            if engine == 'ramsql':
                capabilities = json.loads(subprocess.check_output(
                    [str(self.binary), '--capabilities'], text=True, timeout=30))
                banks, versions = ramsql_banks(self.suite, capabilities['tables'])
                available_cpus = len(os.sched_getaffinity(0))
                workers = min(8, available_cpus)
                argv = [str(self.binary), '--serve', '--memory', '--insecure-local', '--port', str(self.port[engine]),
                        '--workers', str(workers), '--max-clients', '12', '--idle-ms', '300000',
                        '--table-rows', ','.join(map(str, banks)), '--table-versions', ','.join(map(str, versions)),
                        '--work-rows', '4096' if self.suite == 'size-scaling' else '65536', '--result-rows', '2048']
                if self.ramsql_source.get('reactor_cpu_locality') is True:
                    if workers < 2 or workers != available_cpus:
                        raise RuntimeError('RAMSQL receive-CPU locality requires one worker per available CPU (2–8 CPUs)')
                    argv.append('--reactor-cpu-locality')
                if self.ramsql_source.get('reactor_idle_priority') is True:
                    # RAMSQL's opt-in for dedicated hosts: SCHED_IDLE reactors, so a local client is woken on the
                    # CPU that answered it. dbMeter's runner is a dedicated host; nothing else competes for it.
                    argv.append('--reactor-idle-priority')
                capacity_flags = ('--workers', '--max-clients', '--table-rows', '--table-versions', '--work-rows', '--result-rows')
                probe = [str(self.binary), '--machine-capacity']
                for flag in capacity_flags:
                    index = argv.index(flag)
                    probe += argv[index:index + 2]
                # Table banks (RAMSQL 0.5.0's default) pack every table's rows by its schema and refuse the
                # fixed integral-bank and mixed-bank layouts; the pinned strides only apply to older builds.
                integral_words = (None if capabilities.get('table_banks') is True else
                                  integral_bank_words(self.ramsql_source, self.suite, capabilities['tables']))
                if integral_words is not None:
                    if capabilities.get('integral_version_banks') is not True:
                        raise RuntimeError('The pinned executable lacks integral version banks')
                    flags = ['--table-integral-words', ','.join(map(str, integral_words))]
                    if self.suite == 'size-scaling' and self.ramsql_source.get('canonical_lookup') is True:
                        flags.append('--mixed-version-banks')
                    argv += flags
                    dense = json.loads(subprocess.check_output(probe, text=True, timeout=30))
                    self.report['ramsql_dense_startup_bytes'] = dense['legacy_startup_bytes']
                    probe += flags
                    planned = json.loads(subprocess.check_output([str(self.binary), '--capabilities', *probe[2:]], text=True, timeout=30))
                    if planned.get('table_integral_words') != integral_words:
                        raise RuntimeError('RAMSQL did not admit the pinned integral table banks')
                    self.report['ramsql_backing_bytes'] = planned['backing_bytes']
                    if '--mixed-version-banks' in flags:
                        from canonical_lookup import attachment
                        size = planned['experimental_table_map_bytes']
                        if planned['mixed_version_banks'] is not True or type(size) is not int or size <= 0:
                            raise RuntimeError('RAMSQL did not admit the canonical mixed row arena')
                        sessions = self.report.setdefault('canonical_lookup_sessions', [])
                        launcher = self.binary.with_name('pg-local-launcher')
                        canonical = attachment(launcher, self.port[engine], size,
                                               self.out / f'canonical-kernel-{len(sessions)}.log')
                elif self.suite == 'size-scaling' and self.ramsql_source.get('canonical_lookup') is True:
                    # Table banks live in the launcher's shared table map, typed rows in its row section: the same
                    # published kernel reader answers repeated pk reads. Writes retire its plans (the map epoch).
                    from canonical_lookup import attachment
                    planned = json.loads(subprocess.check_output([str(self.binary), '--capabilities', *probe[2:]],
                                                                 text=True, timeout=30))
                    size = planned.get('experimental_table_map_bytes')
                    if type(size) is not int or size <= 0:
                        raise RuntimeError('RAMSQL did not plan a shared table map for its table banks')
                    self.report['ramsql_backing_bytes'] = planned['backing_bytes']
                    sessions = self.report.setdefault('canonical_lookup_sessions', [])
                    launcher = self.binary.with_name('pg-local-launcher')
                    canonical = attachment(launcher, self.port[engine], size,
                                           self.out / f'canonical-kernel-{len(sessions)}.log')
                cache_request = source_read_cache_bytes(self.ramsql_source)
                if cache_request:
                    flags = ['--read-cache-bytes', str(cache_request)]
                    argv += flags
                    probe += flags
                self.report['ramsql_server_arguments'] = argv[1:]
                capacity = json.loads(subprocess.check_output(probe, text=True, timeout=30))
                self.report['ramsql_machine_capacity'] = capacity
                if cache_request:
                    self.report['ramsql_read_cache'] = read_cache_admission(cache_request, capacity)
                self.save()
            else:
                server = next((RUNTIME / 'irdb').rglob('irdbServerConsole.dll'))
                ini = self.work / 'irdb.ini'
                # Fresh synthetic CI data and vendor's public default lab
                # password; never copy the reviewer's supplied private INI.
                ini.write_text('[general]\ndata_dir=' + (self.work / 'irdb-data').as_posix() + '\nport=' + str(self.port[engine]) + '\npassword=!TopSecret\nlog_dir=' + (self.work / 'irdb-logs').as_posix() + '\n' + self.irdb_settings())
                (self.work / 'irdb-data').mkdir(exist_ok=True)
                (self.work / 'irdb-logs').mkdir(exist_ok=True)
                argv = ['dotnet', str(server), str(ini)]
            evidence = None
            with canonical as direct:
                descriptors = ()
                if direct is not None:
                    descriptors, evidence = direct
                    arena, flows = descriptors
                    argv += ['--experimental-table-map-fd', str(arena), '--experimental-flow-map-fd', str(flows)]
                    self.report['ramsql_server_arguments'] = argv[1:]
                    self.save()
                with (self.out / (engine + '-server.log')).open('ab') as log:
                    child = subprocess.Popen(argv, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                             pass_fds=descriptors)
                    try:
                        wait_port(self.port[engine], child)
                        yield child
                    finally:
                        if child.poll() is None:
                            child.terminate()
                            try:
                                child.wait(timeout=15)
                            except subprocess.TimeoutExpired:
                                child.kill()
                                child.wait(timeout=15)
            if evidence is not None:
                sessions.append(evidence)
                self.save()

    def irdb_settings(self):
        return irdb_settings()

    def prepare_irdb_indexes(self, tables=None):
        source = 'live_' + self.suite.replace('-', '_')
        indexed = source + '_clustered'
        if tables is None:
            tables = irdb_index_tables(self.suite)
        classpath = os.pathsep.join(str(ROOT / f'drivers/{name}') for name in
                                   ('jirdb-2025-02-02.jar', 'fastutil-8.5.15.jar'))
        command = ['java', '-Xms32m', '-Xmx256m', '-cp', classpath,
                   ROOT / 'ci/IrdbClusteredReference.java', str(self.port['irdb']), source, indexed,
                   ','.join(f'{table}:{rows}' for table, rows in tables.items())]
        with self.running('irdb'):
            if self.command('irdb-clustered-index-setup', command):
                raise RuntimeError('Vendor clustered index preparation or verification failed')
        config = self.configs['irdb']
        original = config.read_text()
        old = f'jdbc:irdb://127.0.0.1:{self.port["irdb"]}/{source}'
        if original.count(old) != 1:
            raise ValueError('Expected exactly one original IRDB JDBC URL')
        config.write_text(original.replace(old, old + '_clustered'))
        self.report['irdb_reference'] = dict(pin=VERSIONS['irdb'], clustered_indexes=tables,
                                             database=indexed, settings=self.irdb_settings().splitlines(),
                                             setup_log='irdb-clustered-index-setup.log')
        self.save()

    def prepare_configs(self):
        for engine in ENGINES:
            name = 'postgres.properties' if self.suite == 'sales-full' and engine == 'postgres' else 'pg.properties' if engine == 'postgres' else engine + '.properties'
            original = self.folder / name
            changes = dict()
            if engine == 'irdb' and self.suite == 'sales-subset':
                original = self.folder / 'ramsql.properties'
                # Existing full-suite IRDB dialect uses ISO strings instead of
                # DATE literals. This is the only subset SQL adaptation.
                query = self.folder / 'sql/s6_store_category_mix.sql'
                text = query.read_text().replace("DATE '2025-03-01'", "'2025-03-01'").replace("DATE '2025-08-31'", "'2025-08-31'")
                adapted = self.work / 'irdb-store-category.sql'
                adapted.write_text(text)
                changes.update({'driver.jar': ','.join((ROOT / p).as_posix() for p in ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar')),
                                'check.s6_store_category_mix.file': adapted.as_posix(), 'scenario.s6_store_category_mix.file': adapted.as_posix()})
                self.report['irdb_subset_adaptation'] = dict(original_sha256=digest(query), adapted_sha256=digest(adapted), change='Remove only the DATE keyword from two ISO literals, matching original full-suite IRDB dialect; expected CSV unchanged')
            changes['jdbc.url'] = f'jdbc:irdb://127.0.0.1:{self.port[engine]}/live_{self.suite.replace("-", "_")}' if engine == 'irdb' else f'jdbc:postgresql://127.0.0.1:{self.port[engine]}/' + ('ramsql' if engine == 'ramsql' else 'postgres')
            changes['jdbc.user'] = 'default' if engine == 'irdb' else 'postgres'
            changes['jdbc.password'] = '${env:IRDB_PASSWORD:-!TopSecret}' if engine == 'irdb' else ''
            # Adapted configs live outside examples, so resolve all drivers too.
            if 'driver.jar' not in changes:
                changes['driver.jar'] = ','.join((ROOT / p).as_posix() for p in (('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar') if engine == 'irdb' else ('drivers/postgresql-42.7.4.jar',)))
            self.configs[engine] = overlay(original, self.work / (engine + '.properties'), changes)

    def psql(self, source):
        prepared = self.work / ('fresh-' + source.name)
        omitted = fresh_seed(source, prepared)
        self.report.setdefault('fresh_load_preludes', {})[source.name] = dict(
            omitted_missing_table_drops=omitted, original_sha256=digest(source), transfer_sha256=digest(prepared))
        argv = ['docker', 'run', '--rm', '--network', 'host', '-i', '--entrypoint', 'psql', VERSIONS['postgres_image'],
                '-h', '127.0.0.1', '-p', str(self.port['ramsql']), '-U', 'postgres', '-d', 'ramsql', '-q', '-v', 'ON_ERROR_STOP=1']
        with prepared.open('rb') as stream:
            if self.command('ramsql-seed-' + source.stem, argv, stdin=stream):
                raise RuntimeError('Real SQL data transfer failed')

    def export_full(self):
        output = self.work / 'ramsql-full.sql'
        with output.open('w') as sql:
            definitions = {'regions': 'id INT PRIMARY KEY,name TEXT NOT NULL', 'stores': 'id INT PRIMARY KEY,region_id INT NOT NULL,name TEXT NOT NULL',
                           'categories': 'id INT PRIMARY KEY,name TEXT NOT NULL', 'products': 'id INT PRIMARY KEY,category_id INT NOT NULL,unit_price_cents INT NOT NULL',
                           'customers': 'id INT PRIMARY KEY,segment TEXT NOT NULL',
                           'sales': 'id BIGINT PRIMARY KEY,product_id INT NOT NULL,store_id INT NOT NULL,customer_id INT NOT NULL,sale_date DATE NOT NULL,quantity INT NOT NULL,discount_pct INT NOT NULL,amount_cents BIGINT NOT NULL'}
            quoted = {'regions': {1}, 'stores': {2}, 'categories': {1}, 'products': set(), 'customers': {1}, 'sales': {4}}
            expected_counts = dict(zip(TABLES, (5, 200, 20, 1000, 50000, 5000000)))
            hashes = {}
            for table in TABLES:
                path = self.work / (table + '.csv')
                with path.open('wb') as stream:
                    subprocess.run(['docker', 'exec', self.container, 'psql', '-U', 'postgres', '-d', 'postgres', '-q', '-v', 'ON_ERROR_STOP=1', '-c',
                                    f'COPY (SELECT * FROM dbmeter_agg.{table} ORDER BY id) TO STDOUT WITH CSV HEADER'], stdout=stream, check=True)
                sql.write(f'CREATE TABLE {table} ({definitions[table]});\n')
                count = 0
                batch = []
                with path.open(newline='') as stream:
                    rows = csv.reader(stream)
                    next(rows)
                    for row in rows:
                        # Full schema has no NULLs. Preserve CSV values exactly;
                        # the original independent expected CSV verifies data.
                        if any(value == '' for value in row):
                            raise ValueError('Unexpected NULL in the original full dataset')
                        values = ["'" + value.replace("'", "''") + "'" if i in quoted[table] else str(int(value)) for i, value in enumerate(row)]
                        batch.append('(' + ','.join(values) + ')')
                        count += 1
                        if len(batch) == 50:
                            sql.write(f'INSERT INTO {table} VALUES ' + ','.join(batch) + ';\n')
                            batch.clear()
                    if batch:
                        sql.write(f'INSERT INTO {table} VALUES ' + ','.join(batch) + ';\n')
                if count != expected_counts[table]:
                    raise ValueError(f'{table}: expected {expected_counts[table]} actual rows, got {count}')
                hashes[table] = dict(rows=count, sha256=digest(path))
        self.report['full_data_transfer'] = dict(tables=hashes, sql_sha256=digest(output))
        return output

    def setup(self):
        self.prepare_configs()
        with self.running('postgres'):
            # Only the original PostgreSQL config performs setup. RAMSQL's
            # full-suite alpha.2 sample schema is deliberately bypassed.
            command = self.java('check', 'postgres', ['--junit', str(self.out / 'postgres-checks.xml')])
            command.remove('--skip-setup')
            # A reference's failed checks are noted by the evidence (owner's rule: only RAMSQL's own fail the gate).
            self.report['checks']['postgres'] = self.command('postgres-checks', command) == 0
            if self.suite == 'sales-full':
                self.data_files = [self.export_full()]
            elif self.suite == 'sales-subset':
                self.data_files = [ROOT / 'build/sales-agg-subset/ramsql_load.sql']
            else:
                self.data_files = [ROOT / f'build/size-scaling/ramsql_load_t_{size}.sql' for size in SIZES]
            # CopyToIrdb is the original adapter utility, not a replacement DB.
            with self.running('irdb'):
                schema = {'size-scaling': 'dbmeter_size', 'sales-subset': 'dbmeter_agg_subset', 'sales-full': 'dbmeter_agg'}[self.suite]
                tables = ','.join(f't_{size}' for size in SIZES) if self.suite == 'size-scaling' else ','.join(TABLES)
                classpath = os.pathsep.join(str(ROOT / p) for p in ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar', 'drivers/postgresql-42.7.4.jar'))
                argv = ['java', '-Xms32m', '-Xmx256m', '-cp', classpath, 'dbmeter.irdb.CopyToIrdb', '--source',
                        f'jdbc:postgresql://127.0.0.1:{self.port["postgres"]}/postgres', '--source-user', 'postgres', '--source-schema', schema,
                        '--target', f'jdbc:irdb://127.0.0.1:{self.port["irdb"]}/live_{self.suite.replace("-", "_")}', '--tables', tables, '--chunk', '100000']
                if self.command('irdb-copy', argv):
                    raise RuntimeError('Original IRDB transfer failed')
        self.prepare_irdb_indexes()
        # Setup may have two databases resident; no timing occurs until both
        # stop. During timed runs only the selected engine is active.
        for engine in ('irdb', 'ramsql'):
            try:
                self.check_engine(engine)
            except RuntimeError:
                log = self.out / 'ramsql-server.log'
                capacity = engine == 'ramsql' and log.exists() and any(
                    message in log.read_text(errors='replace') for message in ('error: BudgetExceeded', 'error: MemoryReservationFailed'))
                if not capacity:
                    raise
                self.report['checks'][engine] = False
                self.report['gaps'].append('RAMSQL native capacity admission rejected the actual runner/banks; no fixed RAM threshold, sample data or smaller build substituted. See machine budget and server log.')
        self.report['original_input_sha256'] = original_inputs()
        self.save()

    def check_engine(self, engine):
        with self.running(engine):
            if engine == 'ramsql':
                for source in self.data_files:
                    self.psql(source)
            passed = self.command(engine + '-checks', self.java('check', engine, ['--junit', str(self.out / (engine + '-checks.xml'))])) == 0
            self.report['checks'][engine] = passed
            if not passed and engine == 'ramsql':
                self.report['gaps'].append(engine + ' failed original full-suite correctness; no throughput scored for this suite')
            if engine == 'ramsql' and self.suite == 'size-scaling':
                probes = [line.split('.', 2)[1] for line in (self.folder / 'ramsql.properties').read_text().splitlines() if line.startswith('check.cap_') and '.sql=' in line]
                # The original capability probes remain explicit merge
                # blockers. Only the unscored setup instance runs them.
                argv = ['java', '-Xms32m', '-Xmx256m', '-jar', str(ROOT / 'build/dbmeter.jar'), 'check', '--skip-setup', '-c', str(self.configs[engine]), '--only', ','.join(probes), '--junit', str(self.out / 'ramsql-capabilities.xml')]
                self.report['ramsql_capability_probes_passed'] = self.command('ramsql-capabilities', argv) == 0
                if not self.report['ramsql_capability_probes_passed']:
                    self.report['gaps'].append('Original RAMSQL text/column/table capability probes failed; valid read timings do not close those gaps')

    def run(self):
        generator = self.folder / ('gen_expected.py' if self.suite == 'sales-full' else 'gen.py')
        if self.command('original-generator', [sys.executable, '-I', str(generator)]):
            raise RuntimeError('Original generator failed')
        self.setup()
        if not self.report['checks'].get('ramsql', False):
            return
        reused = self.reuse_references()
        for trial in range(self.policy['trials']):
            order = ENGINES[trial % 3:] + ENGINES[:trial % 3]
            for engine in order:
                if engine in reused:
                    continue
                with self.running(engine):
                    if engine == 'ramsql':
                        for source in self.data_files:
                            self.psql(source)
                        if self.command(f'ramsql-trial{trial + 1}-checks', self.java('check', engine)):
                            raise RuntimeError('Fresh RAMSQL data failed correctness')
                    for scenario, clients in self.cases:
                        name = f'{engine}-trial{trial + 1}-{scenario}-{clients}'
                        target = self.out / name
                        tail = ['--set', f'load.threads={clients}', '--set', 'load.warmup=' + self.policy['warmup'],
                                '--set', 'load.duration=' + self.policy['duration'], '--set', 'load.rampUp=' + self.policy['ramp'],
                                '--node', 'local', '--run-id', name, '--out', str(target)]
                        if scenario != 'mixed':
                            tail += ['--only', scenario]
                        before = host_snapshot()
                        code = self.command(name, self.java('load', engine, tail))
                        raw = target / 'local.json'
                        self.report['runs'].append(dict(engine=engine, trial=trial + 1, case=f'{scenario}/{clients}',
                                                        returncode=code, report=str(raw.relative_to(self.out)) if raw.exists() else None,
                                                        host_before=before, host_after=host_snapshot()))
                        self.save()
        self.report['completed'] = True
        self.save()
        self.store_references([engine for engine in REFERENCES if engine not in reused])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--suite', required=True, choices=('size-scaling', 'sales-subset', 'sales-full'))
    parser.add_argument('--profile', required=True, choices=PROFILES)
    parser.add_argument('--size-partition', type=int, choices=SIZE_PARTITIONS)
    parser.add_argument('--query-kind', choices=QUERY_KINDS)
    parser.add_argument('--lookup-clients', type=int, choices=(1, 8))
    args = parser.parse_args()
    if args.query_kind is not None and (args.size_partition is None or args.lookup_clients is not None):
        parser.error('--query-kind requires --size-partition and cannot be combined with --lookup-clients')
    focused = None
    if args.lookup_clients is not None:
        try:
            focused = focused_lookup_case(args.suite, args.profile, args.size_partition, args.lookup_clients)
        except ValueError as error:
            parser.error(str(error))
    campaign = Campaign(args.suite, args.profile, args.size_partition, query_kind=args.query_kind)
    if focused is not None:
        campaign.cases = [focused]
        campaign.report.update(lookup_clients=args.lookup_clients,
                               expected_cases=[f'{focused[0]}/{focused[1]}'])
    try:
        campaign.run()
    except BaseException as error:
        campaign.report['error'] = type(error).__name__ + ': ' + str(error)
        campaign.save()
        raise


if __name__ == '__main__':
    main()

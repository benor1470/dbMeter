"""Run matched production-shaped JDBC workloads on isolated GitHub runners."""
import argparse
import contextlib
import csv
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess

from bootstrap import ROOT, VERSIONS, digest
from evidence import check_xml, percentile
from live_benchmark import Campaign, ENGINES, wait_port

WORKLOADS = {
    'service': dict(title='Customer service reads', description='Weighted customer lookups and store drilldowns', engines=ENGINES),
    'analytics': dict(title='Retail analytics', description='19 verified queries across joins, rollups, ranking and subqueries', engines=ENGINES),
    'transactions': dict(title='Durable transfers', description='Concurrent committed transfers and balance audits', engines=('ramsql', 'postgres')),
}
POLICIES = {
    'smoke': dict(trials=1, ramp=1, warmup=3, seconds=12, rows=200000),
    'standard': dict(trials=3, ramp=5, warmup=15, seconds=60, rows=2000000),
    'sustained': dict(trials=3, ramp=10, warmup=30, seconds=180, rows=2000000),
}
CLIENTS = (1, 4, 8, 16, 32, 48)
TABLE_ROWS = dict(regions=6, stores=300, categories=24, products=2000, customers=100000, days=730, sales=0, accounts=100)
FINGERPRINTS = ('f_sales', 'f_sales2', 'f_dims', 'f_dim_sums', 'f_days', 'z_accounts')


def clients_from(text):
    clients = [int(part) for part in text.split(',')]
    if any(client not in CLIENTS for client in clients) or len(clients) != len(set(clients)):
        raise ValueError('Choose distinct client counts from ' + ', '.join(map(str, CLIENTS)))
    return sorted(clients)


def duration(seconds):
    minutes, rest = divmod(seconds, 60)
    return 'PT' + (f'{minutes}M' if minutes else '') + (f'{rest}S' if rest or not minutes else '')


def measure(raw, policy, clients, engine, scenarios):
    settings = dict(threads=clients, rampUp=duration(policy['ramp']), warmup=duration(policy['warmup']),
                    duration=duration(policy['seconds']))
    if raw.get('dbmeterReport') != 1 or raw.get('database', {}).get('label') != engine or len(raw.get('nodes', [])) != 1:
        raise ValueError('JDBC report has a different engine or node identity')
    if raw['nodes'][0]['settings'] != settings or set(raw['scenarios']) != set(scenarios):
        raise ValueError('JDBC report differs from the requested phases or scenarios')
    seconds = (raw['measuredEnd'] - raw['measuredStart']) / 1000
    if not math.isfinite(seconds) or seconds < policy['seconds'] - .001:
        raise ValueError('Incomplete measurement window')
    problems, details, histograms = [], {}, []
    for name, stats in raw['scenarios'].items():
        count, errors, wrong, verified = (stats[key] for key in ('count', 'errors', 'wrong', 'verified'))
        if any(type(value) is not int or value < 0 for value in (count, errors, wrong, verified)) or wrong > count or verified > count:
            raise ValueError('Invalid JDBC execution counts')
        histogram = stats['latencyMicros']
        if histogram['count'] != count:
            raise ValueError('Latency count differs from successful executions')
        if count:
            histograms.append(histogram)
        if errors or wrong or not count or (name != 'rw_transfer' and verified != count):
            problems.append(f'{name}: {count} completed, {errors} SQL errors, {wrong} mismatches, {verified} verified')
        details[name] = dict(completed=count, errors=errors, wrong=wrong, verified=verified,
                             rate=(count - wrong) / seconds, p99_ms=percentile([histogram], 99) / 1000 if count else None,
                             messages=list(stats.get('errorMessages', {}))[:3])
    return dict(seconds=seconds, rate=sum(row['rate'] for row in details.values()),
                p95_ms=percentile(histograms, 95) / 1000 if histograms else None,
                p99_ms=percentile(histograms, 99) / 1000 if histograms else None,
                scenarios=details, issues=problems, database=raw['database'])


class ProductionCampaign(Campaign):
    def __init__(self, workload, level, clients, *, local=None):
        scope = f'local/{local["id"]}/results' if local else f'production/{workload}'
        super().__init__('sales-subset', 'qualification', artifact_scope=scope, local=local)
        self.workload, self.level, self.clients = workload, level, clients
        self.policy = POLICIES[level]
        self.local = local
        scheduled = WORKLOADS[workload]['engines']
        self.engines = tuple(engine for engine in scheduled if engine != 'irdb' or not local or local['irdb'])
        self.bi = self.work / 'input/examples/bi'
        self.data = self.work / 'input/build/bi'
        self.bi.parent.mkdir(parents=True)
        shutil.copytree(ROOT / 'examples/bi', self.bi)
        self.rows = {'accounts': 100} if workload == 'transactions' else dict(TABLE_ROWS, sales=self.policy['rows'])
        self.scenarios = {'transactions': ('rw_transfer', 'rw_audit'),
                          'service': ('customer_lookup', 'q16_store_drilldown')}.get(workload)
        if self.scenarios is None:
            self.scenarios = tuple(next(line.split('=', 1)[1] for line in
                                  (self.bi / 'common.properties').read_text().splitlines()
                                  if line.startswith('load.scenarios=')).split(','))
        self.report.update(suite='production', workload=workload, policy=self.policy, profile=level,
                           dataset=self.rows, cases=self.scenarios, clients=clients, observations=[],
                           scope='Synchronous durable commits' if workload == 'transactions' else
                           'Memory-resident reads over ordinary loopback TCP',
                           engine_support={engine: 'scheduled' if engine in self.engines else
                                           'IRDB was excluded from this run' if engine in scheduled else
                                           'IRDB does not provide SQL transactions' for engine in ENGINES})
        self.save()

    def sql_folder(self, engine):
        return 'sql-nocache-irdb' if engine == 'irdb' else 'sql-nocache'

    def irdb_database(self):
        return 'live_sales_subset' + ('_clustered' if self.workload == 'service' else '')

    def jdbc(self, engine, verb, extra):
        config = self.bi / ('pg' if engine == 'postgres' else engine)
        if engine == 'irdb':
            url = f'jdbc:irdb://127.0.0.1:{self.port[engine]}/{self.irdb_database()}'
        else:
            database = 'ramsql' if engine == 'ramsql' else 'postgres'
            url = f'jdbc:postgresql://127.0.0.1:{self.port[engine]}/{database}?sslmode=disable'
        drivers = ('build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar', 'drivers/fastutil-8.5.15.jar') if engine == 'irdb' else ('drivers/postgresql-42.7.4.jar',)
        return ['java', '-Duser.timezone=UTC', '-Xmx512m', '-jar', ROOT / 'build/dbmeter.jar', verb,
                '--skip-setup', '-c', config.with_suffix('.properties'), '--set', f'run.databaseLabel={engine}',
                '--set', f'jdbc.url={url}', '--set', 'driver.jar=' + ','.join(str(ROOT / path) for path in drivers),
                '--set', 'bi.sql=' + self.sql_folder(engine), *(['--set', 'jdbc.password='] if engine != 'irdb' else []), *extra]

    def generate(self):
        if self.workload == 'transactions':
            self.data.mkdir(parents=True)
            (self.data / 'accounts.csv').write_text(''.join(f'{key},1000000\n' for key in range(1, 101)))
        elif self.command('generate-bi', [os.sys.executable, '-I', self.bi / 'gen.py', self.rows['sales']], timeout=1200):
            raise RuntimeError('BI dataset generation failed')
        if self.workload == 'service':
            with (self.data / 'customers.csv').open(newline='') as stream:
                customers = list(csv.reader(stream))
            with (self.bi / 'data/customer_reads.csv').open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['id', 'expect'])
                for index in range(256):
                    customer = customers[(index * 7919) % len(customers)]
                    name = f"customer_{customer[0]}.csv"
                    with (self.bi / 'expected/param' / name).open('w', newline='') as answer:
                        csv.writer(answer).writerows((('id', 'segment', 'country', 'signup_year'), customer))
                    writer.writerow([customer[0], '../expected/param/' + name])
            with (self.bi / 'common.properties').open('a') as config:
                config.write('\nscenario.customer_lookup.sql=SELECT id,segment,country,signup_year FROM customers WHERE id=:{id:int}\n'
                             'scenario.customer_lookup.params.file=data/customer_reads.csv\n'
                             'scenario.customer_lookup.params.mode=random\nscenario.customer_lookup.expect.column=expect\n'
                             'scenario.customer_lookup.weight=17\nscenario.q16_store_drilldown.weight=3\n')
        self.report['inputs'] = {name: digest(self.bi / name) for name in ('schema.sql', 'common.properties')}
        self.report['dataset_sha256'] = {table: digest(self.data / f'{table}.csv') for table in self.rows}
        self.save()

    def sql(self, engine, name, stmt, source=None):
        command = [self.local['postgres_bin'] / 'psql'] if self.local else [
            'docker', 'run', '--rm', '--network', 'host', '-i', '--entrypoint', 'psql', VERSIONS['postgres_image']]
        command += ['-X', '-h', '127.0.0.1', '-p', str(self.port[engine]), '-U', 'postgres',
                    '-d', 'postgres' if engine == 'postgres' else 'ramsql', '-v', 'ON_ERROR_STOP=1', '-c', stmt]
        with (source.open('rb') if source else contextlib.nullcontext()) as stream:
            if self.command(name, command, stdin=stream, timeout=1200):
                raise RuntimeError(f'{engine} failed {name}')

    def seed(self, engine, trial):
        schema = (self.bi / 'schema.sql').read_text()
        if self.workload == 'transactions':
            schema = 'CREATE TABLE accounts (id INT PRIMARY KEY, bal_cents BIGINT NOT NULL);'
        if engine == 'postgres':
            schema = 'CREATE SCHEMA bi; SET search_path TO bi;\n' + schema
        self.sql(engine, f'{engine}-{trial}-schema', schema)
        for table in self.rows:
            files = sorted(self.data.glob('sales_*.csv')) if table == 'sales' and engine == 'ramsql' else [self.data / f'{table}.csv']
            qualified = f'bi.{table}' if engine == 'postgres' else table
            for index, source in enumerate(files):
                self.sql(engine, f'{engine}-{trial}-{table}-{index}', f'COPY {qualified} FROM STDIN WITH (FORMAT csv)', source)
        if engine == 'postgres':
            self.sql(engine, f'postgres-{trial}-analyze', 'ANALYZE')

    @contextlib.contextmanager
    def running_ramsql(self, trial, variant=None):
        target = self.out / f'{variant or "ramsql"}-{trial}-server.log'
        caps = json.loads(subprocess.check_output([self.binary, '--capabilities']))
        budgets = [max(rows, 16) for rows in self.rows.values()] + [1] * (caps['tables'] - len(self.rows))
        versions = [max(2, min(rows, 16000000) + 65536) if table == 'sales' else max(rows * 2, 256)
                    for table, rows in self.rows.items()]
        if variant in ('ramsql-row', 'ramsql-row-indexed'):
            # RamSQL 0.4.3 rebuilds the table into a spare slot when adding an index.
            rebuild_slot = len(self.rows)
            budgets[rebuild_slot] = self.rows['sales']
            versions.append(versions[list(self.rows).index('sales')])
        if self.workload == 'transactions':
            versions = [65536]
        versions += [2] * (caps['tables'] - len(versions))
        storage = ['--data', str(self.work / f'trial-{trial}.wal'), '--create-data'] if self.workload == 'transactions' else ['--memory']
        argv = [self.binary, '--serve', '--insecure-local', '--port', str(self.port['ramsql']), *storage,
                '--max-clients', str(max(self.clients) + 4), '--workers', str(min(4, len(os.sched_getaffinity(0)))),
                '--idle-ms', '300000', '--table-rows', ','.join(map(str, budgets)),
                '--table-versions', ','.join(map(str, versions)),
                '--work-rows', '262144' if self.workload == 'analytics' else '65536', '--result-rows', '4096']
        if 'sales' in self.rows:
            argv += ['--tx-writes', '1048576']
            # Table banks (RAMSQL 0.5.0's default) pack sales by its schema and refuse --table-integral-words.
            if variant not in ('ramsql-row', 'ramsql-row-indexed') and caps.get('table_banks') is not True:
                argv += ['--table-integral-words', ','.join('7' if index == 6 else '0' for index in range(caps['tables']))]
        if variant in ('ramsql-cached', 'ramsql-candidate-cached'):
            argv += ['--read-cache-bytes', str(64 << 20)]
        self.report['ramsql_arguments'] = list(map(str, argv[1:]))
        if variant:
            self.report.setdefault('ramsql_variant_arguments', {})[variant] = self.report['ramsql_arguments']
        self.save()
        with target.open('wb') as log, subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT) as process:
            try:
                wait_port(self.port['ramsql'], process)
                yield
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=15)

    def prepare_irdb(self):
        with self.running('postgres'):
            self.seed('postgres', 'irdb-source')
            with self.running('irdb'):
                classpath = os.pathsep.join(str(ROOT / path) for path in (
                    'build/irdb-jdbc.jar', 'drivers/jirdb-2025-02-02.jar',
                    'drivers/fastutil-8.5.15.jar', 'drivers/postgresql-42.7.4.jar'))
                args = ['java', '-Xmx1g', '-cp', classpath, 'dbmeter.irdb.CopyToIrdb', '--source',
                        f'jdbc:postgresql://127.0.0.1:{self.port["postgres"]}/postgres', '--source-user', 'postgres',
                        '--source-schema', 'bi', '--target', f'jdbc:irdb://127.0.0.1:{self.port["irdb"]}/live_sales_subset',
                        '--tables', ','.join(self.rows), '--chunk', '100000']
                if self.command('irdb-copy', args, timeout=1200):
                    raise RuntimeError('IRDB could not import the shared BI dataset')
        if self.workload == 'service':
            config = self.work / 'clustered-irdb.properties'
            config.write_text(f'jdbc:irdb://127.0.0.1:{self.port["irdb"]}/live_sales_subset\n')
            self.configs['irdb'] = config
            self.prepare_irdb_indexes({'customers': self.rows['customers']})

    def check(self, engine, name, cases):
        report = self.out / (name + '.xml')
        if self.command(name, self.jdbc(engine, 'check', ['--only', ','.join(cases), '--junit', report])):
            raise RuntimeError(f'{name} failed')
        check_xml(report, set(cases))

    def prepare_trial(self, engine, label, trial):
        """Apply workload-specific database settings before the correctness check."""

    def run_trial(self, engine, trial, variant=None):
        label = variant or engine
        with (self.running_ramsql(trial, variant) if engine == 'ramsql' else self.running(engine)):
            if engine == 'ramsql' or (engine == 'postgres' and (trial == 1 or self.workload == 'transactions')):
                if engine == 'postgres':
                    self.sql(engine, f'postgres-{trial}-reset', 'DROP SCHEMA IF EXISTS bi CASCADE')
                self.seed(engine, trial)
            self.prepare_trial(engine, label, trial)
            if self.workload == 'transactions' and engine == 'postgres':
                self.sql(engine, f'postgres-{trial}-durability', "DO $$ BEGIN IF current_setting('fsync') <> 'on' OR current_setting('synchronous_commit') <> 'on' OR current_setting('full_page_writes') <> 'on' THEN RAISE EXCEPTION 'Durable settings are required'; END IF; END $$")
            self.check(engine, f'{label}-{trial}-baseline', ('z_accounts',) if self.workload == 'transactions' else FINGERPRINTS)
            for clients in self.clients:
                name = f'{label}-{trial}-{clients}'
                print(f'{label}, trial {trial}/{self.policy["trials"]}, {clients} clients', flush=True)
                raw = self.out / name / 'local.json'
                tail = ['--only', ','.join(self.scenarios), '--run-id', name, '--node', 'local', '--out', raw.parent,
                        '--set', f'load.threads={clients}', '--set', f'load.rampUp={self.policy["ramp"]}s',
                        '--set', f'load.warmup={self.policy["warmup"]}s', '--set', f'load.duration={self.policy["seconds"]}s']
                code = self.command(name, self.jdbc(engine, 'load', tail), timeout=self.policy['seconds'] + 600)
                observation = dict(engine=engine, trial=trial, clients=clients, issues=[])
                if variant:
                    observation['variant'] = variant
                try:
                    observation.update(measure(json.loads(raw.read_text()), self.policy, clients, engine, self.scenarios))
                    if code and not observation['issues']:
                        observation['issues'].append(f'JDBC process exited with {code}')
                    if self.workload == 'transactions':
                        self.check(engine, name + '-balance', ('z_accounts',))
                except (OSError, ValueError, KeyError, RuntimeError) as error:
                    observation['issues'].append(str(error))
                for issue in observation['issues']:
                    print(f'{name}: {issue}', flush=True)
                self.report['observations'].append(observation)
                self.save()

    def run(self):
        self.generate()
        unavailable = {}
        if 'irdb' in self.engines:
            try:
                self.prepare_irdb()
            except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                unavailable['irdb'] = str(error)
        for trial in range(1, self.policy['trials'] + 1):
            offset = (trial - 1) % len(self.engines)
            order = self.engines[offset:] + self.engines[:offset]
            for engine in order:
                try:
                    if engine in unavailable:
                        raise RuntimeError(unavailable[engine])
                    self.run_trial(engine, trial)
                except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
                    self.report['gaps'].append(f'{engine} trial {trial}: {error}')
                    self.save()

    def publish(self):
        rows = []
        for clients in self.clients:
            for engine in ENGINES:
                windows = [row for row in self.report['observations'] if row['clients'] == clients and row['engine'] == engine]
                status = ('excluded' if engine in WORKLOADS[self.workload]['engines'] else 'unsupported') if engine not in self.engines else (
                    'verified' if len(windows) == self.policy['trials'] and not any(window['issues'] for window in windows) else 'incomplete')
                row = dict(engine=engine, clients=clients, status=status, windows=windows)
                if status == 'verified':
                    for metric in ('rate', 'p95_ms', 'p99_ms'):
                        row[metric] = statistics.median(window[metric] for window in windows)
                rows.append(row)
        result = {key: self.report[key] for key in ('workload', 'profile', 'dataset', 'scope', 'ci', 'ramsql', 'gaps', 'engine_support')}
        result.update(schema=1, completed=all(row['status'] in ('verified', 'unsupported', 'excluded') for row in rows),
                      policy=self.policy, cpu_count=self.report['environment']['logical_cpus'],
                      memory_bytes=self.report['environment']['memory_total_bytes'], rows=rows)
        if self.local:
            result['local'] = dict(id=self.local['id'], platform=self.report['environment']['platform'],
                                   checkout_revision=self.local['revision'], checkout_dirty=self.local['dirty'],
                                   dependencies=self.local['dependencies'])
        result['reference'] = (dict(postgres=self.local['dependencies']['postgres']) if self.local else
                               dict(postgres_image=VERSIONS['postgres_image']))
        if 'irdb' in self.engines:
            result['reference']['irdb'] = dict(version=VERSIONS['irdb']['version'], settings=self.irdb_settings().splitlines())
        (self.out / 'dashboard.json').write_text(json.dumps(result, indent=2) + '\n')
        return result['completed']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workload', required=True, choices=WORKLOADS)
    parser.add_argument('--profile', required=True, choices=POLICIES)
    parser.add_argument('--clients', type=clients_from, required=True)
    args = parser.parse_args()
    campaign = ProductionCampaign(args.workload, args.profile, args.clients)
    try:
        campaign.run()
    finally:
        complete = campaign.publish()
    if not complete:
        raise SystemExit('One or more engine comparisons are incomplete. See the raw benchmark artifact.')


if __name__ == '__main__':
    main()

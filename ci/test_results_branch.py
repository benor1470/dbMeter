"""Results kept on the benchmark-results branch: per-run summaries, history.csv, concurrent pushes, engine reuse."""
import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import results_branch

try:
    import numpy  # noqa: F401
    import cacheproof_benchmark
except ImportError:  # the harness job has no numpy; the cache-proof job installs it
    cacheproof_benchmark = None


def git(*args, cwd):
    subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True)


class ResultsBranchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git('init', '-q', '--bare', 'origin.git', cwd=self.root)
        for clone in ('a', 'b'):
            if clone == 'b':
                git('clone', '-q', '-b', 'main', 'origin.git', clone, cwd=self.root)
            else:
                git('clone', '-q', 'origin.git', clone, cwd=self.root)
            git('config', 'user.name', 'test', cwd=self.root / clone)
            git('config', 'user.email', 'test@example.invalid', cwd=self.root / clone)
            if clone == 'a':
                (self.root / 'a/file').write_text('x')
                git('add', 'file', cwd=self.root / 'a')
                git('commit', '-qm', 'init', cwd=self.root / 'a')
                git('push', '-q', 'origin', 'HEAD:main', cwd=self.root / 'a')
        art = self.root / 'artifacts'
        (art / 'advantage-decision').mkdir(parents=True)
        (art / 'cacheproof-evidence').mkdir()
        (art / 'advantage-decision/advantage.json').write_text('{"qualified": true}')
        (art / 'cacheproof-evidence/summary.json').write_text(json.dumps(dict(valid=True, rows=[
            dict(clients=1, engines=dict(ramsql=dict(median_qps=1.0))),
            dict(clients=8, engines=dict(ramsql=dict(median_qps=10.84), postgres=dict(median_qps=20.7)))])))
        (art / 'cacheproof-evidence/raw-report.json').write_text('{}')
        self.cwd = os.getcwd()

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def run_in(self, clone, run_id, extra=None):
        os.chdir(self.root / clone)
        target = self.root / f'results-{run_id}'
        results_branch.checkout(target)
        with mock.patch.dict(os.environ, GITHUB_RUN_ID=str(run_id)):
            results_branch.record(self.root / 'artifacts', target)
        if extra:
            extra(target)
        return target

    def test_concurrent_runs_all_land_and_history_lists_each(self):
        first = self.run_in('a', 101)
        second = self.run_in('b', 102)          # checked out before 101 is pushed
        results_branch.publish(first, 'run 101')

        def engine_result(target):
            (target / 'cacheproof/postgres').mkdir(parents=True)
            (target / 'cacheproof/postgres/k.json').write_text('{}')
        os.chdir(self.root / 'a')
        third = self.run_in('a', 103, engine_result)
        results_branch.publish(third, 'run 103')
        results_branch.publish(second, 'run 102')   # rejected once, then rebased onto 101 and 103

        final = self.root / 'final'
        git('clone', '-q', '-b', results_branch.BRANCH, str(self.root / 'origin.git'), 'final', cwd=self.root)
        self.assertFalse((final / 'file').exists(), 'the results branch must not carry the source tree')
        self.assertTrue((final / 'cacheproof/postgres/k.json').exists())
        with (final / 'history.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r['run'] for r in rows], ['101', '102', '103'])
        self.assertEqual(rows[0]['original_gate'], 'True')
        self.assertEqual(rows[0]['cacheproof_8_ramsql'], '10.84')
        self.assertEqual(rows[0]['cacheproof_8_irdb'], '')
        kept = sorted(p.name for p in (final / 'runs').rglob('*') if p.is_file())
        self.assertNotIn('raw-report.json', kept)

    def test_parallel_suites_that_delete_the_same_file_and_add_their_own(self):
        base = self.run_in('a', 301, lambda t: (t / 'cacheproof').mkdir() or (t / 'cacheproof/latest.json').write_text('{}'))
        results_branch.publish(base, 'base')
        suites = []
        for clone, suite in (('a', 'skew'), ('b', 'writes')):
            def write(target, suite=suite):
                (target / 'cacheproof/latest.json').unlink()
                (target / 'cacheproof/latest').mkdir()
                (target / f'cacheproof/latest/{suite}.json').write_text(suite)
            suites.append(self.run_in(clone, f'30{len(suites) + 2}', write))
        for target in suites:   # the second push is rejected and must land on top of the first
            results_branch.publish(target, 'suite')
        git('clone', '-q', '-b', results_branch.BRANCH, str(self.root / 'origin.git'), 'final', cwd=self.root)
        final = self.root / 'final/cacheproof'
        self.assertEqual(sorted(p.name for p in (final / 'latest').iterdir()), ['skew.json', 'writes.json'])
        self.assertFalse((final / 'latest.json').exists())
        with (self.root / 'final/history.csv').open() as f:
            self.assertEqual([r['run'] for r in csv.DictReader(f)], ['301', '302', '303'])

    def test_publishing_nothing_new_makes_no_commit(self):
        target = self.run_in('a', 201)
        results_branch.publish(target, 'run 201')
        results_branch.publish(target, 'again')
        log = subprocess.run(['git', 'log', '--oneline', f'origin/{results_branch.BRANCH}'], cwd=target,
                             capture_output=True, text=True).stdout
        self.assertEqual(len(log.splitlines()), 1)


@unittest.skipIf(cacheproof_benchmark is None, 'numpy is not installed')
class EngineReuseTests(unittest.TestCase):
    def test_key_follows_the_settings_and_the_runner(self):
        settings = dict(sales_rows=1000, profile='smoke', clients=[1, 8], pool=100)
        key, parts = cacheproof_benchmark.engine_key('postgres', settings)
        self.assertEqual(key, cacheproof_benchmark.engine_key('postgres', dict(settings))[0])
        self.assertNotEqual(key, cacheproof_benchmark.engine_key('postgres', dict(settings, pool=101))[0])
        with mock.patch.dict(os.environ, RUNNER_CLASS='bigger-runner'):
            self.assertNotEqual(key, cacheproof_benchmark.engine_key('postgres', settings)[0])
        self.assertIn('harness', parts)
        for reported in (15.4, 15.8, 16.3):
            with mock.patch.object(cacheproof_benchmark.os, 'sysconf', side_effect=lambda n: 2**20 if n == 'SC_PAGE_SIZE' else int(reported * 1024)):
                self.assertEqual(cacheproof_benchmark.memory_class(), 16)

    def test_only_clean_freshly_measured_engines_are_stored(self):
        with tempfile.TemporaryDirectory() as tmp:
            results = Path(tmp)
            records = dict(postgres=dict(runs=[dict(report='/raw/report.json', result=dict(qps=1))]),
                           irdb=dict(runs=[]), ramsql=dict(runs=[], reused_from=dict(key='old')))
            summary = dict(engine_issues=dict(irdb=['wrong answers']), rows=[], issues=[], valid=False,
                           sources={}, profile='smoke', clients=[1], pool=1, meta={}, suite='mix')
            keys = {e: (f'{e}-key', dict(engine=e)) for e in records}
            with mock.patch.object(cacheproof_benchmark, 'markdown', return_value='md'):
                cacheproof_benchmark.store(results, summary, records, keys, ['postgres', 'irdb'], dict(run_url='u'))
            stored = json.loads((results / 'cacheproof/postgres/postgres-key.json').read_text())
            self.assertNotIn('report', stored['runs'][0])
            self.assertEqual(stored['key'], 'postgres-key')
            self.assertFalse((results / 'cacheproof/irdb').exists())
            self.assertFalse((results / 'cacheproof/ramsql').exists(), 'a reused result is not stored again')
            self.assertTrue((results / 'cacheproof/latest/mix.json').exists())

    def test_summary_scores_writes_cold_start_and_skips_irdb_where_it_cannot_run(self):
        b = cacheproof_benchmark
        templates = {t.name: dict(qps=1.0, p50_ms=1.0) for t in b.cacheproof.TEMPLATES}
        result = lambda qps: dict(qps=qps, count=100, errors=0, wrong=0, verified=100, p99_ms=5.0, exhausted=[],
                                  templates=templates, missing=[])
        record = lambda engine, qps, writes: dict(engine=engine, checks_passed=True, cold=dict(result=result(qps / 2)),
                                                  runs=[dict(trial=1, clients=8, result=result(qps), writes=writes)])
        records = dict(postgres=record('postgres', 10, dict(tps=50, count=500, errors=0, p99_ms=3)),
                       ramsql=record('ramsql', 25, dict(tps=0, count=0, errors=0, p99_ms=0)))
        meta = dict(suite='writes', suite_title='w', skew=False, writers=2, cold_start=True, sales_rows=1000,
                    not_applicable=b.SUITES['writes']['not_applicable'])
        summary = b.summarize(records, 'smoke', [8], 100, meta)
        self.assertEqual(summary['issues'], ['RAMSQL trial 1: the writers completed no update'])
        row = summary['rows'][0]
        self.assertEqual(row['ratio_to_fastest'], 2.5)
        self.assertTrue(row['advantage'], 'PostgreSQL is the only reference that applies')
        self.assertEqual(row['engines']['postgres']['writes_tps'], 50)
        text = b.markdown(summary)
        self.assertIn('IRDB: not run. IRDB does not support changing data.', text)
        self.assertNotIn('IRDB q/s', text)
        self.assertNotIn('DuckDB q/s', text)
        self.assertIn('ClickHouse: not run.', text)
        self.assertIn('Ratios are against PostgreSQL. Bold', text)
        self.assertIn('First seconds after loading', text)
        self.assertIn('Writes during the reads', text)

    def test_capacity_records_an_engine_that_cannot_hold_the_data_and_still_rejects_wrong_answers(self):
        b = cacheproof_benchmark
        templates = {t.name: dict(qps=1.0, p50_ms=1.0) for t in b.cacheproof.TEMPLATES}
        result = lambda qps, wrong=0: dict(qps=qps, count=100, errors=0, wrong=wrong, verified=100, p99_ms=5.0,
                                           exhausted=[], templates=templates, missing=[])
        ran = lambda engine, qps, wrong=0: dict(engine=engine, checks_passed=True,
                                                runs=[dict(trial=1, clients=8, result=result(qps, wrong))])
        refused = ('RuntimeError: server on port 5433 exited before accepting connections (exit code 1); server '
                   'output:\nramsql: startup needs 19.44 GiB (20880912384 bytes) of memory, but this machine grants '
                   '14.71 GiB: 14.96 GiB available, 0.25 GiB kept for the OS.\n  Lower --table-rows, --work-rows, '
                   '--result-rows or --max-clients, start with --capacity auto to size every budget from this '
                   'machine, or free memory.\nerror: BudgetExceeded')
        meta = dict(suite='capacity-32m', suite_title='c', sales_rows=32_000_000, capacity_suite=True,
                    machine=dict(memory_gb=15.6, cpus=4))
        records = dict(duckdb=ran('duckdb', 30), ramsql=dict(engine='ramsql', error=refused))
        summary = b.summarize(records, 'smoke', [8], 100, meta)
        self.assertTrue(summary['valid'], summary['issues'])
        self.assertEqual(summary['capacity'], dict(duckdb=dict(ran=True, reason=None),
                                                   ramsql=dict(ran=False, reason=refused)))
        text = b.markdown(summary)
        self.assertIn('### Capacity: 32,000,000 sales rows on this machine (15.6 GB, 4 CPUs)', text)
        self.assertIn('| RAMSQL | **no** | - | startup needs 19.44 GiB (20880912384 bytes) of memory, but this '
                      'machine grants 14.71 GiB: 14.96 GiB available, 0.25 GiB kept for the OS. |', text)
        self.assertIn('| DuckDB | yes |', text)
        records['duckdb'] = ran('duckdb', 30, wrong=3)
        self.assertFalse(b.summarize(records, 'smoke', [8], 100, meta)['valid'], 'wrong answers still invalidate')
        records['duckdb'] = dict(engine='duckdb', error='out of memory')
        self.assertFalse(b.summarize(records, 'smoke', [8], 100, meta)['valid'], 'no engine ran at all')

    def test_capacity_suites_keep_the_oracle_work_of_the_scale_suite(self):
        suites = cacheproof_benchmark.SUITES
        scale = suites['scale']['sales_rows'] * suites['scale']['pool']
        for name in ('capacity-8m', 'capacity-16m', 'capacity-32m'):
            self.assertTrue(suites[name]['capacity'])
            self.assertEqual(suites[name]['sales_rows'] * suites[name]['pool'], scale, name)


if __name__ == '__main__':
    unittest.main()

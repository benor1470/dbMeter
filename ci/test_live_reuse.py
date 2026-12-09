import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import live_benchmark as live


def campaign(out):
    """A Campaign with only what the reference reuse reads: no engines, binaries or runner needed."""
    c = live.Campaign.__new__(live.Campaign)
    c.suite, c.profile, c.policy = 'sales-subset', 'smoke', live.PROFILES['smoke']
    c.cases = [('mixed', 1), ('mixed', 8)]
    c.report = dict(runs=[], size_partition=None)
    c.out = out
    return c


class ReferenceReuseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'out').mkdir()
        env = mock.patch.dict(os.environ, BENCHMARK_RESULTS=str(self.tmp / 'results'), RUNNER_CLASS='ubuntu-24.04')
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop('BENCHMARK_RERUN', None)

    def store(self, c, engine, cases=None):
        key, parts = c.reference_key(engine)
        runs = [dict(trial=1, case=case, raw=dict(engine=engine, case=case)) for case in (cases or ('mixed/1', 'mixed/8'))]
        path = c.reference_path(engine)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(dict(engine=engine, key=key, key_parts=parts, run_url='https://run/1',
                                        recorded='2026-12-10T00:00:00Z', runs=runs)))

    def test_stored_reference_trials_are_put_back_and_only_they_are_skipped(self):
        c = campaign(self.tmp / 'out')
        self.store(c, 'postgres')
        self.assertEqual(c.reuse_references(), ['postgres'])
        self.assertEqual(sorted(r['case'] for r in c.report['runs']), ['mixed/1', 'mixed/8'])
        run = c.report['runs'][0]
        self.assertEqual((run['engine'], run['returncode'], run['reused_from']), ('postgres', 0, 'https://run/1'))
        self.assertEqual(json.loads((c.out / run['report']).read_text())['engine'], 'postgres')
        self.assertEqual(c.report['reused_references']['postgres']['run_url'], 'https://run/1')

    def test_incomplete_records_and_rerun_measure_again(self):
        c = campaign(self.tmp / 'out')
        self.store(c, 'irdb', cases=('mixed/1',))
        self.assertEqual(c.reuse_references(), [])
        with mock.patch.dict(os.environ, BENCHMARK_RERUN='true'):
            self.store(c, 'postgres')
            self.assertEqual(c.reuse_references(), [])

    def test_key_follows_runner_cases_and_pins_but_not_ramsql(self):
        c = campaign(self.tmp / 'out')
        key = c.reference_key('postgres')[0]
        with mock.patch.dict(os.environ, RUNNER_CLASS='ubuntu-24.04-16core'):
            self.assertNotEqual(c.reference_key('postgres')[0], key)
        c.cases = [('mixed', 1)]
        self.assertNotEqual(c.reference_key('postgres')[0], key)
        c.cases = [('mixed', 1), ('mixed', 8)]
        with mock.patch.dict(live.VERSIONS, ramsql=dict(revision='another build')):
            self.assertEqual(c.reference_key('postgres')[0], key)
        self.assertNotEqual(c.reference_key('irdb')[0], key)


if __name__ == '__main__':
    unittest.main()

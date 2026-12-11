"""Cache-proof evidence: only RAMSQL's own errors and wrong answers invalidate; a reference's are noted."""
import unittest

try:
    import numpy  # noqa: F401
    import cacheproof_benchmark as cb
except ImportError:  # the workload generator needs numpy
    cb = None


def trial(qps, wrong=0, errors=0):
    return dict(qps=qps, p99_ms=10.0, wrong=wrong, errors=errors, verified=1000, templates={},
                exhausted=[], missing=[])


@unittest.skipIf(cb is None, 'numpy is not installed')
class ReferenceErrorsAreNoted(unittest.TestCase):
    def records(self, irdb_wrong=0, ramsql_wrong=0):
        records = {}
        for engine in cb.ENGINES:
            qps = 1000.0 if engine == 'ramsql' else 100.0
            wrong = irdb_wrong if engine == 'irdb' else ramsql_wrong if engine == 'ramsql' else 0
            runs = [dict(trial=t, clients=8, result=trial(qps + t, wrong=wrong if t == 3 else 0)) for t in (1, 2, 3)]
            records[engine] = dict(checks_passed=True, runs=runs)
        return records

    def summary(self, records):
        return cb.summarize(records, 'qualification', [8], 1000, {})

    def test_clean_evidence_is_valid(self):
        result = self.summary(self.records())
        self.assertTrue(result['valid'])
        self.assertTrue(result['rows'][0]['advantage'])

    def test_a_reference_wrong_answer_is_noted(self):
        result = self.summary(self.records(irdb_wrong=1))
        self.assertTrue(result['valid'])
        self.assertTrue(result['rows'][0]['advantage'])
        self.assertIn('IRDB trial 3, 8 clients: 1 wrong', result['reference_notes'])
        self.assertTrue(result['engine_issues']['irdb'])  # not stored for reuse
        self.assertIn('noted', cb.markdown(dict(result, sales_rows=1, ramsql_storage='typed')))

    def test_a_ramsql_wrong_answer_invalidates(self):
        result = self.summary(self.records(ramsql_wrong=1))
        self.assertFalse(result['valid'])
        self.assertIn('RAMSQL trial 3, 8 clients: 1 wrong', result['issues'])

    def test_a_missing_reference_report_still_invalidates(self):
        records = self.records()
        records['irdb']['runs'].pop()
        self.assertFalse(self.summary(records)['valid'])


if __name__ == '__main__':
    unittest.main()

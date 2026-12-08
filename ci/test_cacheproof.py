"""The cache-proof workload: disjoint, distinct parameter pools whose fingerprints match the complete answers."""
import csv
from pathlib import Path
import tempfile
import unittest

try:
    import numpy  # noqa: F401
    import cacheproof
except ImportError:  # the harness job has no numpy; the cache-proof job installs it
    cacheproof = None


@unittest.skipIf(cacheproof is None, 'numpy is not installed')
class CacheProofWorkload(unittest.TestCase):
    skew = False

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.out = Path(cls.directory.name)
        cls.data = cacheproof.generate(cls.out, 20000, slices=3, pool=40, workers=2, skew=cls.skew)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def rows(self, template, s):
        with open(self.out / 'params' / f'{template.name}-{s}.csv', newline='') as f:
            return list(csv.DictReader(f))

    def test_data_matches_the_bi_generator_formulas(self):
        # First and last sales rows of examples/bi/gen.py, derived by hand from its formulas.
        db = cacheproof.Data(20000, self.skew)
        self.assertEqual(self.data[0], 20000)
        self.assertEqual(self.data[1], 20000 * 20001 // 2)
        product = (1 * 1103515245) % cacheproof.P % 2000 + 1
        self.assertEqual(db.by_id['product'][0], product)
        self.assertEqual(db.by_id['region'].tolist(), db.st_region[db.by_id['store']].tolist())

    def test_every_parameter_row_is_new_across_all_slices(self):
        for template in cacheproof.TEMPLATES:
            seen = set()
            for s in range(3):
                rows = self.rows(template, s)
                self.assertEqual(len(rows), 40)
                for row in rows:
                    key = tuple((k, v) for k, v in row.items() if not k.startswith('e_'))
                    self.assertNotIn(key, seen, template.name)
                    seen.add(key)

    def test_answers_depend_on_the_parameters(self):
        for template in cacheproof.TEMPLATES:
            prints = {tuple(r[k] for k in ('e_n', 'e_sa', 'e_sw')) for s in range(3) for r in self.rows(template, s)}
            self.assertGreater(len(prints), 20, template.name)

    def test_fingerprints_match_complete_answers(self):
        db = cacheproof.Data(20000, self.skew)
        for template in cacheproof.TEMPLATES:
            for row in self.rows(template, 1)[:5]:
                params = {}
                for k, v in row.items():
                    if k.startswith('e_'):
                        continue
                    v = int(v) if v.lstrip('-').isdigit() else v
                    params[k] = int(numpy.searchsorted(cacheproof.DATE_KEYS, v)) if k in cacheproof.DAY_PARAMS else v
                expected = tuple(int(row[k]) for k in ('e_n', 'e_sa', 'e_sw'))
                self.assertEqual(cacheproof.fingerprint(template.oracle(db, params)), expected, template.name)

    def test_statements_bind_every_parameter_and_fingerprint(self):
        for template in cacheproof.TEMPLATES:
            sql = (self.out / 'sql' / f'{template.name}.sql').read_text()
            for name in self.rows(template, 0)[0]:
                self.assertIn(':{' + name, sql, template.name)
            self.assertNotIn('$rand', sql)

    def test_checks_cover_three_rows_of_each_template(self):
        text = (self.out / 'checks.properties').read_text()
        for template in cacheproof.TEMPLATES:
            for c in range(3):
                for kind in ('rows', 'fp'):
                    self.assertIn(f'check.{template.name}_{c}_{kind}.file=', text)


class SkewedWorkload(CacheProofWorkload):
    skew = True

    def test_most_sales_belong_to_the_hot_customers_and_stores(self):
        c = cacheproof.Data(20000, skew=True).by_id
        self.assertGreater((c['customer'] <= cacheproof.HOT_CUSTOMERS).mean(), 0.75)
        self.assertGreater((c['store'] <= cacheproof.HOT_STORES).mean(), 0.45)

    def test_sales_files_and_fingerprints_follow_the_skew(self):
        db = cacheproof.Data(20000, skew=True)
        with tempfile.TemporaryDirectory() as tmp:
            cacheproof.write_sales(db, tmp, tmp, chunk=8000)
            rows = [list(map(int, line.split(','))) for line in Path(tmp, 'sales.csv').read_text().splitlines()]
            self.assertEqual(len(rows), 20000)
            self.assertEqual(sum(r[4] for r in rows), db.fingerprint()[5])
            self.assertEqual(sorted(p.name for p in Path(tmp).glob('sales_*.csv')), ['sales_0.csv', 'sales_1.csv', 'sales_2.csv'])
            f2 = Path(tmp, 'f_sales2.csv').read_text().splitlines()[1].split(',')
            self.assertEqual([int(v) for v in f2], db.fingerprint()[5:])


@unittest.skipIf(cacheproof is None, 'numpy is not installed')
class ReferenceWrongAnswers(unittest.TestCase):
    """A reference's rare wrong answer is disclosed; a frequent one, or any from RAMSQL, voids the evidence."""

    def summary(self, wrong):
        import cacheproof_benchmark as cb
        def record(engine, qps):
            w = wrong.get(engine, 0)
            result = dict(qps=qps, count=10000, errors=0, wrong=w, verified=10000 - w, p99_ms=1.0, exhausted=[],
                          missing=[], templates={})
            return dict(checks_passed=True, runs=[dict(trial=1, clients=8, result=result)])
        records = {'postgres': record('postgres', 100), 'irdb': record('irdb', 120), 'ramsql': record('ramsql', 400)}
        return cb.summarize(records, 'smoke', (8,), 20000, {})

    def test_rare_reference_wrong_answer_is_a_note(self):
        s = self.summary({'irdb': 1})
        self.assertTrue(s['valid'], s['issues'])
        self.assertEqual(1, len(s['notes']))
        self.assertIn('IRDB', s['notes'][0])
        self.assertTrue(s['rows'][0]['advantage'])

    def test_frequent_reference_wrong_answers_void_the_evidence(self):
        s = self.summary({'irdb': 11})
        self.assertFalse(s['valid'])
        self.assertEqual([], s['notes'])

    def test_any_ramsql_wrong_answer_voids_the_evidence(self):
        s = self.summary({'ramsql': 1})
        self.assertFalse(s['valid'])
        self.assertEqual([], s['notes'])


if __name__ == '__main__':
    unittest.main()

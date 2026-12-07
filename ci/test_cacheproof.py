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
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.out = Path(cls.directory.name)
        cls.data = cacheproof.generate(cls.out, 20000, slices=3, pool=40, workers=2)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def rows(self, template, s):
        with open(self.out / 'params' / f'{template.name}-{s}.csv', newline='') as f:
            return list(csv.DictReader(f))

    def test_data_matches_the_bi_generator_formulas(self):
        # First and last sales rows of examples/bi/gen.py, derived by hand from its formulas.
        db = cacheproof.Data(20000)
        self.assertEqual(self.data[0], 20000)
        self.assertEqual(self.data[1], 20000 * 20001 // 2)
        product = (1 * 1103515245) % cacheproof.P % 2000 + 1
        self.assertEqual(db.by_id['product'][0], product)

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
        db = cacheproof.Data(20000)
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


if __name__ == '__main__':
    unittest.main()

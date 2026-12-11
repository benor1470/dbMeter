"""Combined release evidence must cover the same binary and both IRDB modes."""
import copy
import unittest

from combined_qualification import BI_CASES, VARIANTS, decide
from live_benchmark import cases


class CombinedQualificationTests(unittest.TestCase):
    def setUp(self):
        self.source = dict(revision='a' * 40)
        self.binary = 'b' * 64
        self.original = dict(
            qualified=True, merge_allowed=True, errors=[], minimum_ratio=2.0,
            max_p99_ratio=1.1, fetch_all_correctness_status='success',
            suites=[dict(suite='size-scaling', source_revision=self.source['revision'], binary_sha256=self.binary,
                         rows=[dict(case=f'{name}/{clients}') for name, clients in cases('size-scaling', size, kind)])
                    for size in (100000, 1000000) for kind in ('pk', 'filter', 'topn')]
                   + [dict(suite=suite, source_revision=self.source['revision'], binary_sha256=self.binary,
                           rows=[dict(case='mixed/1'), dict(case='mixed/8')]) for suite in ('sales-subset', 'sales-full')],
        )
        scenarios = {case: dict(errors=0, wrong=0, verified=10, completed=10)
                     for case in BI_CASES}
        self.bi = dict(
            case='paired-retail', complete=True, gaps=[], cases=sorted(BI_CASES),
            ramsql_candidate=dict(source=self.source, binary_sha256=self.binary),
            policy=dict(trials=2, ramp=3, warmup=8, seconds=60, rows=2000000),
            rows=[dict(variant=variant, verified=True, clients=8,
                       windows=[dict(issues=[], clients=8, rate=rate,
                                     scenarios=copy.deepcopy(scenarios))
                                for rate in ((80, 90) if variant == 'ramsql-candidate' else (20, 30))])
                  for variant in sorted(VARIANTS)],
        )

    def test_compares_weakest_candidate_window_to_strongest_irdb(self):
        result = decide(self.original, self.bi, self.source)
        self.assertTrue(result['qualified'])
        self.assertAlmostEqual(result['bi_ratio'], 80 / 30)

        ir = next(row for row in self.bi['rows'] if row['variant'] == 'irdb-result-cache')
        ir['windows'][0]['rate'] = 80
        self.assertFalse(decide(self.original, self.bi, self.source)['qualified'])

    def test_rejects_a_different_binary_even_from_the_same_commit(self):
        self.original['suites'][0]['binary_sha256'] = 'c' * 64
        with self.assertRaisesRegex(ValueError, 'different executable pins'):
            decide(self.original, self.bi, self.source)

    def test_rejects_unverified_bi_scenario(self):
        row = next(row for row in self.bi['rows'] if row['variant'] == 'ramsql-candidate')
        row['windows'][0]['scenarios']['q09_store_month_stats']['verified'] -= 1
        with self.assertRaisesRegex(ValueError, 'unverified queries'):
            decide(self.original, self.bi, self.source)

    def test_reference_wrong_answers_are_noted_not_failed(self):
        row = next(row for row in self.bi['rows'] if row['variant'] == 'irdb-reviewer')
        scenario = row['windows'][0]['scenarios']['q09_store_month_stats']
        scenario['wrong'] += 1
        row['windows'][1]['issues'] = ['q09_store_month_stats: 1 mismatches']
        row['verified'] = False
        result = decide(self.original, self.bi, self.source)
        self.assertTrue(any('irdb-reviewer' in note for note in result['reference_notes']))

    def test_rejects_missing_irdb_cache_configuration(self):
        self.bi['rows'] = [row for row in self.bi['rows'] if row['variant'] != 'irdb-result-cache']
        with self.assertRaisesRegex(ValueError, 'engine configurations'):
            decide(self.original, self.bi, self.source)


class OriginalCoverageTests(CombinedQualificationTests):
    def test_accepts_query_kind_partitions_and_a_deferred_size_scaling(self):
        self.assertTrue(decide(self.original, self.bi, self.source)['qualified'])
        self.original['suites'] = [s for s in self.original['suites'] if s['suite'] != 'size-scaling']
        with self.assertRaisesRegex(ValueError, 'unchanged gate'):
            decide(self.original, self.bi, self.source)
        self.original['size_scaling_included'] = False
        self.assertTrue(decide(self.original, self.bi, self.source)['qualified'])

    def test_rejects_a_missing_or_repeated_case(self):
        self.original['suites'][0]['rows'] = self.original['suites'][0]['rows'][:1]
        with self.assertRaisesRegex(ValueError, 'unchanged gate'):
            decide(self.original, self.bi, self.source)
        self.original['suites'][0]['rows'] *= 2
        with self.assertRaisesRegex(ValueError, 'unchanged gate'):
            decide(self.original, self.bi, self.source)

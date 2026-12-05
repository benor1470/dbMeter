"""Verify that incomplete or incorrectly configured trials cannot show a lead."""
import unittest

from production_benchmark import POLICIES, measure


class ProductionEvidence(unittest.TestCase):
    def setUp(self):
        self.record = dict(dbmeterReport=1, database={'label': 'ramsql'}, measuredStart=1000, measuredEnd=13000,
                           nodes=[{'settings': dict(threads=1, rampUp='PT1S', warmup='PT3S', duration='PT12S')}],
                           scenarios={'lookup': dict(count=12, verified=12, errors=0, wrong=0,
                                                    latencyMicros=dict(count=12, subBits=5, buckets={'1': 12}, min=1, max=1))})

    def verify(self):
        return measure(self.record, POLICIES['smoke'], 1, 'ramsql', ('lookup',))

    def test_verified_trial(self):
        result = self.verify()
        self.assertEqual(result['rate'], 1)
        self.assertEqual(result['issues'], [])

    def test_wrong_result_marks_trial_incomplete(self):
        self.record['scenarios']['lookup'].update(wrong=1, verified=11)
        self.assertIn('1 mismatches', self.verify()['issues'][0])

    def test_early_finish_is_rejected(self):
        self.record['measuredEnd'] -= 3000
        with self.assertRaisesRegex(ValueError, 'Incomplete measurement window'):
            self.verify()

    def test_wrong_client_count_is_rejected(self):
        self.record['nodes'][0]['settings']['threads'] = 4
        with self.assertRaisesRegex(ValueError, 'requested phases'):
            self.verify()

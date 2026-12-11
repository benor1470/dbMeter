"""Synthetic gate unit fixtures are never benchmark evidence or live results."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import os
from unittest.mock import patch
import xml.etree.ElementTree as ET

import evidence
from bootstrap import VERSIONS, source_read_cache_bytes
from live_benchmark import PROFILES, ENGINES, cases, fresh_seed, read_cache_admission, irdb_index_tables, irdb_settings
from runner import actions_context, validate_same_run


class GateContracts(unittest.TestCase):
    def run_complete_gate_with_fetch_status(self, status, suites=evidence.SUITES, size_scaling=None):
        # Isolate the cross-job prerequisite: all speed summaries are already
        # qualified synthetic fixtures, never live performance evidence.
        for suite in suites:
            folder = self.folder / suite
            folder.mkdir(exist_ok=True)
            (folder / 'campaign.json').write_text(json.dumps({'suite': suite}))

        def qualified(folder):
            return dict(suite=folder.name, profile='qualification', qualified=True,
                        size_partition=None, source_revision=VERSIONS['ramsql']['revision'],
                        input_revision='b' * 40, binary_sha256='c' * 64, socket_probe_sha256='6' * 64,
                        ci=self.campaign['ci'], rows=[], issues=[])

        with patch.object(evidence, 'ROOT', self.folder), \
                patch.object(evidence, 'summarize', side_effect=qualified), \
                patch.object(evidence.subprocess, 'check_output', return_value='b' * 40), \
                patch.object(evidence, 'actions_context', return_value=self.campaign['ci']), \
                patch.object(evidence, 'publish'), \
                patch('sys.argv', ['evidence.py', 'gate', '--root', str(self.folder)]), \
                patch.dict(os.environ):
            if size_scaling is not None:
                os.environ['DBMETER_SIZE_SCALING'] = size_scaling
            else:
                os.environ.pop('DBMETER_SIZE_SCALING', None)
            if status is None:
                os.environ.pop('DBMETER_FETCH_ALL_RESULT', None)
            else:
                os.environ['DBMETER_FETCH_ALL_RESULT'] = status
            if status == 'success':
                evidence.main()
            else:
                with self.assertRaises(SystemExit) as failure:
                    evidence.main()
                self.assertEqual(failure.exception.code, 1)
        return json.loads((self.folder / 'reports/advantage.json').read_text())

    def test_winning_speed_cannot_hide_failed_missing_or_skipped_fetch_all(self):
        for status in ('failure', 'cancelled', 'skipped', None):
            with self.subTest(status=status):
                result = self.run_complete_gate_with_fetch_status(status)
                self.assertFalse(result['qualified'])
                self.assertFalse(result['merge_allowed'])
                self.assertTrue(any('fetch-all' in error for error in result['errors']))

    def test_size_scaling_is_required_unless_the_run_defers_it_to_the_daily_run(self):
        sales = ('sales-subset', 'sales-full')
        result = self.run_complete_gate_with_fetch_status('success', sales, size_scaling='false')
        self.assertTrue(result['qualified'])
        self.assertFalse(result['size_scaling_included'])
        for flag in (None, 'true'):
            with self.subTest(flag=flag):
                with self.assertRaises(SystemExit):
                    self.run_complete_gate_with_fetch_status('success', sales, size_scaling=flag)
                result = json.loads((self.folder / 'reports/advantage.json').read_text())
                self.assertFalse(result['qualified'])
                self.assertTrue(any('size-scaling' in error for error in result['errors']))

    def test_complete_gate_accepts_successful_fetch_all_prerequisite(self):
        result = self.run_complete_gate_with_fetch_status('success')
        self.assertTrue(result['qualified'])

    def test_size_partitions_cover_each_original_case_once(self):
        first = set(cases('size-scaling', 100000))
        second = set(cases('size-scaling', 1000000))
        self.assertFalse(first & second)
        self.assertEqual(first | second, set(cases('size-scaling')))
        self.assertTrue(evidence.complete_partitions('size-scaling', [1000000, 100000]))
        self.assertTrue(evidence.complete_partitions('size-scaling', [None]))
        for incomplete in ([], [100000], [100000, 100000], [None, 100000, 1000000]):
            self.assertFalse(evidence.complete_partitions('size-scaling', incomplete))
        self.assertFalse(evidence.complete_partitions('sales-full', [100000, 1000000]))
        with self.assertRaises(ValueError):
            cases('sales-full', 100000)
        with self.assertRaises(ValueError):
            cases('size-scaling', 512)

    def test_query_kind_partitions_cover_each_original_case_once(self):
        parts = [(size, kind) for size in (100000, 1000000) for kind in ('pk', 'filter', 'topn')]
        seen = [case for size, kind in parts for case in cases('size-scaling', size, kind)]
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(set(seen), set(cases('size-scaling')))
        self.assertTrue(evidence.complete_partitions('size-scaling', list(reversed(parts))))
        for incomplete in (parts[1:], parts + [parts[0]], parts[:3] + [1000000], parts + [None]):
            self.assertFalse(evidence.complete_partitions('size-scaling', incomplete))
        self.assertEqual(evidence.campaign_scope('size-scaling', 100000, 'topn'), 'size-scaling-100000-topn')
        for bad in ((None, 'pk'), (100000, 'mixed'), (512, 'pk')):
            with self.assertRaises(ValueError):
                cases('size-scaling', *bad)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)
        input_manifest = {'unit-test-fixture': 'a' * 64}
        manifest_bytes = json.dumps(input_manifest, sort_keys=True, separators=(',', ':')).encode('ascii')
        self.enterContext(patch('live_benchmark.ORIGINAL_INPUTS_SHA256', hashlib.sha256(manifest_bytes).hexdigest()))
        source = VERSIONS['ramsql']
        image_sha = source.get('release', {}).get('image_sha256', 'c' * 64)
        self.campaign = dict(schema=1, suite='sales-subset', profile='qualification', policy=PROFILES['qualification'],
                             expected_cases=[f'{name}/{clients}' for name, clients in cases('sales-subset')],
                             checks=dict.fromkeys(ENGINES, True), completed=True, gaps=[], runs=[],
                             original_input_sha256=input_manifest,
                             input_revision='b' * 40,
                             ci=dict(provider='github-actions', repository='benor1470/dbMeter', run_id='123',
                                     run_attempt='1', runner_name='synthetic-unit-fixture', runner_os='Linux', checkout_revision='b' * 40),
                             ramsql=dict(source=copy.deepcopy(source), binary_sha256=image_sha))
        if 'socket_redirection' in VERSIONS:
            self.campaign['socket_redirection'] = dict(
                source=copy.deepcopy(VERSIONS['socket_redirection']), mode='duplex', probe_sha256='6' * 64,
                wire={'control/AF_INET': [64, 64], 'control/AF_INET6': [64, 64],
                      'duplex/AF_INET': [0, 0], 'duplex/AF_INET6': [0, 0]},
                sessions=[dict(port=5432, cgroup=f'/dbmeter-loopback-fixture-{i}') for i in range(4)],
            )
        if 'dependency_manifest_sha256' in source:
            self.campaign['ramsql']['dependency_manifest_sha256'] = source['dependency_manifest_sha256']
        self.campaign['irdb_reference'] = dict(pin=copy.deepcopy(VERSIONS['irdb']),
                                              clustered_indexes=irdb_index_tables('sales-subset'),
                                              settings=irdb_settings().splitlines(),
                                              database='live_sales_subset_clustered')
        cache_request = source_read_cache_bytes(source)
        if cache_request:
            self.pin_cache(cache_request)
        else:
            self.campaign['ramsql_server_arguments'] = (
                ['--reactor-cpu-locality'] * (source.get('reactor_cpu_locality') is True) +
                ['--reactor-idle-priority'] * (source.get('reactor_idle_priority') is True))
        for engine in ENGINES:
            xml = ET.Element('testsuite')
            for name in {'a_totals'} | evidence.MIXED['sales-subset']:
                ET.SubElement(xml, 'testcase', name=name)
            ET.ElementTree(xml).write(self.folder / (engine + '-checks.xml'))
            for scenario, clients in cases('sales-subset'):
                for trial in (1, 2, 3):
                    count = 1000 if engine == 'ramsql' else 200
                    latency = 16 if engine == 'ramsql' else 24
                    raw = dict(dbmeterReport=1, measuredStart=100000, measuredEnd=160000,
                               database=dict(label=engine),
                               nodes=[dict(settings=dict(threads=clients, duration='PT1M', warmup='PT15S', rampUp='PT5S'))],
                               scenarios={name: dict(count=count, errors=0, latencyMicros=dict(subBits=5, count=count, min=latency, max=latency, buckets={str(latency): count})) for name in evidence.MIXED['sales-subset']})
                    name = f'{engine}-{clients}-{trial}.json'
                    (self.folder / name).write_text(json.dumps(raw))
                    self.campaign['runs'].append(dict(engine=engine, case=f'{scenario}/{clients}', trial=trial, returncode=0, report=name))

    def test_focused_lookup_cannot_qualify_a_full_partition(self):
        for size, clients in ((100000, 8), (1000000, 1), (1000000, 8)):
            with self.subTest(size=size, clients=clients):
                case = f's{size}_pk/{clients}'
                self.campaign.update(suite='size-scaling', size_partition=size, lookup_clients=clients,
                                     expected_cases=[case], runs=[], ramsql_capability_probes_passed=True)
                (self.folder / 'campaign.json').write_text(json.dumps(self.campaign))
                with self.assertRaisesRegex(ValueError, 'matrix/policy changed'):
                    evidence.summarize(self.folder)
                with self.assertRaisesRegex(ValueError, 'scheduled client count'):
                    evidence.summarize(self.folder, lookup_clients=8 if clients == 1 else 1)
                result = evidence.summarize(self.folder, lookup_clients=clients)
                self.assertFalse(result['qualified'])
                self.assertFalse(result['lookup_threshold_met'])
                self.assertEqual([row['case'] for row in result['rows']], [case])

    def result(self):
        (self.folder / 'campaign.json').write_text(json.dumps(self.campaign))
        return evidence.summarize(self.folder)

    def pin_cache(self, request):
        capacity = dict(startup_fits=True, read_cache_bytes=request, read_cache_region_bytes=request,
                        read_cache_entries=1, read_cache_rows_per_entry=1)
        startup = ['--read-cache-bytes', str(request)]
        if self.campaign['ramsql']['source'].get('reactor_cpu_locality') is True:
            startup.append('--reactor-cpu-locality')
        if self.campaign['ramsql']['source'].get('reactor_idle_priority') is True:
            startup.append('--reactor-idle-priority')
        self.campaign.update(ramsql_server_arguments=startup,
                             ramsql_machine_capacity=capacity, ramsql_read_cache=read_cache_admission(request, capacity))

    def mutate_raw(self, change, engine='ramsql'):
        for run in self.campaign['runs']:
            if run['engine'] == engine:
                path = self.folder / run['report']
                raw = json.loads(path.read_text())
                change(raw)
                path.write_text(json.dumps(raw))

    def test_complete_qualification_fixture_passes(self):
        result = self.result()
        self.assertTrue(result['qualified'])
        scenario = result['rows'][0]['scenarios']['s1_region']
        self.assertEqual(scenario['ramsql']['median_qps'], 1000 / 60)
        self.assertEqual(scenario['irdb']['median_p99_us'], 24)

    def test_socket_proof_is_required_for_every_session(self):
        proof = self.campaign.pop('socket_redirection', None)
        if proof is None:
            self.skipTest('No socket-redirection candidate is configured')
        self.assertFalse(self.result()['qualified'])
        self.campaign['socket_redirection'] = proof
        proof['sessions'].pop()
        self.assertFalse(self.result()['qualified'])

    def test_cache_qualification_requires_pinned_request_manifest_and_admission(self):
        source = dict(VERSIONS['ramsql'], read_cache_bytes=268435456, dependency_manifest_sha256='d' * 64)
        self.campaign['ramsql'].update(source=source, dependency_manifest_sha256='d' * 64)
        self.pin_cache(source['read_cache_bytes'])
        with patch.dict(VERSIONS, ramsql=source):
            result = self.result()
            self.assertTrue(result['qualified'])
            self.assertIn('Opt-in cache diagnostic', evidence.markdown(result))
            correct = copy.deepcopy(self.campaign)
            for field, label in (('ramsql_read_cache', 'cache provenance'),
                                 ('ramsql_machine_capacity', 'cache provenance'),
                                 ('ramsql_server_arguments', 'cache provenance')):
                with self.subTest(field=field):
                    self.campaign = dict(correct)
                    self.campaign.pop(field)
                    outcome = self.result()
                    self.assertFalse(outcome['qualified'])
                    self.assertTrue(any(label in issue for issue in outcome['issues']))
            self.campaign = copy.deepcopy(correct)
            self.campaign['ramsql_server_arguments'][1] = '0'
            self.assertFalse(self.result()['qualified'])
            self.campaign = copy.deepcopy(correct)
            self.campaign['ramsql']['dependency_manifest_sha256'] = 'c' * 64
            self.assertFalse(self.result()['qualified'])

    def test_correctness_outcome_is_independent_of_timing_evidence(self):
        self.campaign['runs'] = []
        result = self.result()
        self.assertTrue(result['correctness_evidence_passed'])
        self.assertFalse(result['qualified'])

        self.campaign['checks']['ramsql'] = False
        result = self.result()
        self.assertFalse(result['correctness_evidence_passed'])
        self.assertIn('Original RAMSQL correctness checks did not pass', result['correctness_issues'])

    def test_reference_check_failure_is_noted_not_failed(self):
        self.assertTrue(self.result()['qualified'])
        self.campaign['checks']['irdb'] = False
        result = self.result()
        self.assertTrue(result['qualified'])
        self.assertIn('irdb: original correctness checks did not pass', result['reference_notes'])

    def test_release_campaign_requires_pinned_binary(self):
        release_source = dict(VERSIONS['ramsql'], release={'image_sha256': 'c' * 64})
        self.campaign['ramsql']['source'] = release_source
        self.campaign['ramsql']['binary_sha256'] = 'c' * 64
        with patch.dict(VERSIONS, ramsql=release_source):
            self.assertTrue(self.result()['qualified'])
            self.campaign['ramsql']['binary_sha256'] = 'd' * 64
            self.assertIn('RAMSQL binary differs from pinned published release', self.result()['issues'])

    def test_locality_campaign_requires_the_startup_flag(self):
        source = dict(VERSIONS['ramsql'], reactor_cpu_locality=True, reactor_idle_priority=False)
        self.campaign['ramsql']['source'] = source
        with patch.dict(VERSIONS, ramsql=source):
            self.campaign['ramsql_server_arguments'] = ['--reactor-cpu-locality']
            self.assertTrue(self.result()['qualified'])
            for startup in ([], ['--reactor-cpu-locality'] * 2):
                self.campaign['ramsql_server_arguments'] = startup
                result = self.result()
                self.assertFalse(result['qualified'])
                self.assertIn('RAMSQL receive-CPU locality arguments differ from the pin', result['issues'])

    def test_idle_priority_campaign_requires_the_startup_flag(self):
        source = dict(VERSIONS['ramsql'], reactor_cpu_locality=True, reactor_idle_priority=True)
        self.campaign['ramsql']['source'] = source
        with patch.dict(VERSIONS, ramsql=source):
            self.campaign['ramsql_server_arguments'] = ['--reactor-cpu-locality', '--reactor-idle-priority']
            self.assertTrue(self.result()['qualified'])
            for startup in (['--reactor-cpu-locality'], ['--reactor-cpu-locality'] + ['--reactor-idle-priority'] * 2):
                self.campaign['ramsql_server_arguments'] = startup
                result = self.result()
                self.assertFalse(result['qualified'])
                self.assertIn('RAMSQL reactor idle-priority arguments differ from the pin', result['issues'])

    def test_canonical_lookup_requires_the_attached_kernel_path(self):
        source = dict(VERSIONS['ramsql'], canonical_lookup=True)
        attached = ['--experimental-table-map-fd', '3', '--experimental-flow-map-fd', '4']

        def campaign(kind='pk', sessions=(dict(direct_replies=1000),), startup=attached):
            return dict(suite='size-scaling', query_kind=kind, canonical_lookup_sessions=list(sessions),
                        ramsql_server_arguments=startup)
        self.assertTrue(evidence.canonical_lookup_attached(source, campaign()))
        self.assertTrue(evidence.canonical_lookup_attached(source, campaign('filter', [dict(direct_replies=0)])))
        self.assertFalse(evidence.canonical_lookup_attached(source, campaign(sessions=[])))
        self.assertFalse(evidence.canonical_lookup_attached(source, campaign(sessions=[dict(direct_replies=0)])))
        self.assertFalse(evidence.canonical_lookup_attached(source, campaign(startup=[])))
        self.assertTrue(evidence.canonical_lookup_attached(dict(source, canonical_lookup=False), campaign(sessions=[])))
        self.assertTrue(evidence.canonical_lookup_attached(source, dict(campaign(sessions=[]), suite='sales-subset')))

    def test_smoke_can_never_qualify(self):
        self.campaign.update(profile='smoke', policy=PROFILES['smoke'])
        self.assertFalse(self.result()['qualified'])

    def test_local_campaign_cannot_qualify(self):
        self.campaign.pop('ci')
        self.assertFalse(self.result()['qualified'])

    def test_diagnostic_campaign_cannot_qualify(self):
        self.campaign['diagnostic_only'] = True
        self.assertFalse(self.result()['qualified'])

    def test_wrong_ci_provider_cannot_qualify(self):
        self.campaign['ci']['provider'] = 'local'
        self.assertFalse(self.result()['qualified'])

    def test_missing_runner_identity_cannot_qualify(self):
        self.campaign['ci'].pop('runner_name')
        self.assertFalse(self.result()['qualified'])

    def test_missing_ci_attempt_cannot_qualify(self):
        self.campaign['ci'].pop('run_attempt')
        self.assertFalse(self.result()['qualified'])

    def test_different_ci_checkout_cannot_qualify(self):
        self.campaign['ci']['checkout_revision'] = 'c' * 40
        self.assertFalse(self.result()['qualified'])

    def test_mixed_ci_run_attempts_rejected(self):
        current = copy.deepcopy(self.campaign['ci'])
        validate_same_run(self.campaign['ci'], current)
        for key, value in (('run_id', '456'), ('run_attempt', '2'), ('checkout_revision', 'c' * 40)):
            changed = dict(current, **{key: value})
            with self.assertRaises(ValueError):
                validate_same_run(changed, current)

    def test_local_throughput_entry_point_rejected(self):
        with patch.dict('os.environ', {}, clear=True), self.assertRaises(RuntimeError):
            actions_context('b' * 40)

    def test_error_cannot_be_counted_as_fast_query(self):
        self.mutate_raw(lambda raw: next(iter(raw['scenarios'].values())).update(errors=1))
        self.assertFalse(self.result()['qualified'])

    def test_empty_scenario_blocks_claim(self):
        self.mutate_raw(lambda raw: next(iter(raw['scenarios'].values())).update(count=0))
        self.assertFalse(self.result()['qualified'])

    def test_missing_reference_blocks_claim(self):
        self.campaign['runs'] = [r for r in self.campaign['runs'] if r['engine'] != 'irdb']
        self.assertFalse(self.result()['qualified'])

    def test_missing_trial_blocks_claim(self):
        self.campaign['runs'].pop()
        self.assertFalse(self.result()['qualified'])

    def test_duplicate_trial_blocks_claim(self):
        self.campaign['runs'].append(copy.deepcopy(self.campaign['runs'][0]))
        self.assertFalse(self.result()['qualified'])

    def test_wrong_client_count_blocks_claim(self):
        self.mutate_raw(lambda raw: raw['nodes'][0]['settings'].update(threads=99))
        self.assertFalse(self.result()['qualified'])

    def test_wrong_engine_label_blocks_claim(self):
        self.mutate_raw(lambda raw: raw['database'].update(label='postgres'))
        self.assertFalse(self.result()['qualified'])

    def test_overlapping_trial_ranges_block_claim(self):
        run = self.campaign['runs'][0]
        path = self.folder / run['report']
        raw = json.loads(path.read_text())
        raw['measuredEnd'] = 700000
        path.write_text(json.dumps(raw))
        result = self.result()
        self.assertTrue(any(row.get('ratio_to_fastest', 0) >= 2 for row in result['rows']))
        self.assertFalse(result['qualified'])

    def test_short_window_blocks_claim(self):
        self.mutate_raw(lambda raw: raw.update(measuredEnd=100001))
        self.assertFalse(self.result()['qualified'])

    def test_short_requested_phase_blocks_claim(self):
        self.mutate_raw(lambda raw: raw['nodes'][0]['settings'].update(duration='PT3S'))
        self.assertFalse(self.result()['qualified'])

    def test_dropped_mixed_query_blocks_claim(self):
        self.mutate_raw(lambda raw: raw['scenarios'].pop('s6_store_category_mix'))
        self.assertFalse(self.result()['qualified'])

    def test_corrupt_histogram_blocks_claim(self):
        self.mutate_raw(lambda raw: next(iter(raw['scenarios'].values()))['latencyMicros'].update(count=5))
        self.assertFalse(self.result()['qualified'])

    def test_failed_correctness_blocks_claim(self):
        self.campaign['checks']['ramsql'] = False
        self.assertFalse(self.result()['qualified'])

    def test_missing_original_csv_check_blocks_claim(self):
        tree = ET.parse(self.folder / 'ramsql-checks.xml')
        tree.getroot().remove(list(tree.getroot())[0])
        tree.write(self.folder / 'ramsql-checks.xml')
        self.assertFalse(self.result()['qualified'])

    def test_skipped_correctness_blocks_claim(self):
        tree = ET.parse(self.folder / 'ramsql-checks.xml')
        ET.SubElement(list(tree.getroot())[0], 'skipped')
        tree.write(self.folder / 'ramsql-checks.xml')
        self.assertFalse(self.result()['qualified'])

    def test_insignificant_throughput_blocks_claim(self):
        self.mutate_raw(lambda raw: raw.update(measuredEnd=340000))
        self.assertFalse(self.result()['qualified'])

    def test_tail_latency_regression_blocks_claim(self):
        def change(raw):
            for value in raw['scenarios'].values():
                count = value['count']
                value['latencyMicros'].update(min=31, max=31, buckets={'31': count})
        self.mutate_raw(change)
        self.assertFalse(self.result()['qualified'])

    def test_source_substitution_blocks_claim(self):
        self.campaign['ramsql']['source']['revision'] = 'd' * 40
        self.assertFalse(self.result()['qualified'])

    def test_unindexed_or_differently_cached_reference_blocks_claim(self):
        original = copy.deepcopy(self.campaign['irdb_reference'])
        for key in ('pin', 'clustered_indexes', 'settings', 'database'):
            with self.subTest(field=key):
                self.campaign['irdb_reference'] = copy.deepcopy(original)
                self.campaign['irdb_reference'].pop(key)
                result = self.result()
                self.assertFalse(result['qualified'])
                self.assertIn('IRDB reference indexes/cache/vendor provenance missing or inconsistent',
                              result['correctness_issues'])

    def test_reference_indexes_cover_every_original_primary_key(self):
        self.assertEqual(irdb_index_tables('size-scaling'),
                         {f't_{size}': size for size in (100, 512, 1000, 10000, 100000, 1000000)})
        self.assertEqual(irdb_index_tables('sales-full')['sales'], 5000000)
        self.assertEqual(irdb_index_tables('sales-subset')['sales'], 1000000)

    def test_reviewer_input_substitution_blocks_correctness_and_claim(self):
        self.campaign['original_input_sha256']['unit-test-fixture'] = 'd' * 64
        result = self.result()
        self.assertFalse(result['correctness_evidence_passed'])
        self.assertFalse(result['qualified'])
        self.assertIn('Input manifest differs from the original reviewer files', result['correctness_issues'])

    def test_traversal_blocks_claim(self):
        self.campaign['runs'][0]['report'] = '../outside.json'
        self.assertFalse(self.result()['qualified'])

    def test_bucket_boundary_matches_documented_format(self):
        histogram = dict(subBits=5, count=2, min=32, max=33, buckets={'32': 1, '33': 1})
        self.assertEqual(evidence.percentile([histogram], 50), 32)
        self.assertEqual(evidence.percentile([histogram], 99), 33)

    def test_fresh_seed_omits_only_missing_table_prelude(self):
        original = self.folder / 'input.sql'
        target = self.folder / 'output.sql'
        body = b"CREATE TABLE sales(id INT);\nINSERT INTO sales VALUES(1);\n"
        original.write_bytes(b'-- original generator\nDROP TABLE sales;\n' + body)
        self.assertEqual(fresh_seed(original, target), ['sales'])
        self.assertEqual(target.read_bytes(), b'-- original generator\n' + body)
        self.assertIn(b'DROP TABLE sales;', original.read_bytes())

    def test_fresh_seed_rejects_drop_after_data(self):
        original = self.folder / 'input.sql'
        original.write_bytes(b'CREATE TABLE sales(id INT);\nDROP TABLE sales;\n')
        with self.assertRaises(ValueError):
            fresh_seed(original, self.folder / 'output.sql')

    def test_fresh_seed_rejects_unrelated_drop(self):
        original = self.folder / 'input.sql'
        original.write_bytes(b'DROP TABLE application_data;\n')
        with self.assertRaises(ValueError):
            fresh_seed(original, self.folder / 'output.sql')


if __name__ == '__main__':
    unittest.main()

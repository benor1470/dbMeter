"""Contracts for the published RAMSQL artifact input and dataset bank sizes."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from bootstrap import source_capacity_flags

from bootstrap import digest, download, install_release, workflow_matrices
from live_benchmark import SIZES, integral_bank_words, ramsql_banks


class ReleaseInputTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.runtime = Path(directory.name)
        revision = 'a' * 40
        tag, version, target = 'ci-test', '0.3.0-beta.2', 'x86_64-linux'
        self.spec = {'revision': revision, 'release': {'tag': tag, 'version': version}}
        published = self.runtime / 'published' / tag
        published.mkdir(parents=True)
        prefix = f'ramsql-{version}-{target}'
        self.archive = published / (prefix + '.tar.gz')
        self.image = b'\x7fELF synthetic release fixture'
        with tarfile.open(self.archive, 'w:gz') as archive:
            image = tarfile.TarInfo(prefix + '/ramsql')
            image.size = len(self.image)
            archive.addfile(image, io.BytesIO(self.image))
        archive_sha = digest(self.archive)
        image_sha = hashlib.sha256(self.image).hexdigest()
        self.spec['release'].update(archive_sha256=archive_sha, image_sha256=image_sha)
        runtime_proof = dict(target=target, revision=revision, version=version, archive=self.archive.name,
                             archive_sha256=archive_sha, image_sha256=image_sha, passed=True)
        self.manifest_path = published / 'release-manifest.json'
        self.manifest = dict(schema=1, project='ramsql', revision=revision, version=version, targets=[
            dict(target=target, revision=revision, version=version, hosted_runtime_evidence=runtime_proof,
                 artifacts=[dict(file=self.archive.name, bytes=self.archive.stat().st_size, sha256=archive_sha)],
                 provenance=dict(toolchain={}, capabilities={}))
        ])
        self.write_manifest()

    def write_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding='utf8')
        self.spec['release']['manifest_sha256'] = digest(self.manifest_path)

    def test_installs_the_tested_bytes(self):
        install_release(self.spec, self.runtime)
        self.assertEqual((self.runtime / 'ramsql/bin/ramsql').read_bytes(), self.image)
        proof = json.loads((self.runtime / 'ramsql-provenance.json').read_text(encoding='utf8'))
        self.assertEqual(proof['source'], self.spec)
        self.assertEqual(proof['binary_sha256'], self.spec['release']['image_sha256'])

    def test_rejects_corrupt_download(self):
        with self.archive.open('ab') as archive:
            archive.write(b'additional bytes')
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
            install_release(self.spec, self.runtime)

    def test_verifies_published_dependency_against_the_source_and_release(self):
        revision = self.spec['revision']
        source = self.archive.parent / 'ramsql-source.tar.gz'
        zpm = dict(archive='https://github.com/SB0LTD/zpm/archive/' + 'b' * 40 + '.tar.gz', sha256='c' * 64)
        contents = (f'.{{ .zpm = .{{ .url = "{zpm["archive"]}", .hash = "{zpm["sha256"]}" }} }}').encode()
        with tarfile.open(source, 'w:gz') as archive:
            member = tarfile.TarInfo(f'ramsql-{revision}/build.sig.zon')
            member.size = len(contents)
            archive.addfile(member, io.BytesIO(contents))
        manifest_digest = hashlib.sha256(contents).hexdigest()
        self.spec.update(url=f'https://github.com/SB0LTD/ramsql/archive/{revision}.tar.gz',
                         sha256=digest(source), dependency_manifest_sha256=manifest_digest)
        provenance = self.manifest['targets'][0]['provenance']
        provenance['zpm'] = zpm
        self.write_manifest()
        install_release(self.spec, self.runtime)
        proof = json.loads((self.runtime / 'ramsql-provenance.json').read_text(encoding='utf8'))
        self.assertEqual(proof['dependency_manifest_sha256'], manifest_digest)
        self.spec['dependency_manifest_sha256'] = 'd' * 64
        with self.assertRaisesRegex(ValueError, 'dependency manifest differs'):
            install_release(self.spec, self.runtime)
        self.spec['dependency_manifest_sha256'] = manifest_digest
        provenance['zpm']['sha256'] = 'd' * 64
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'ZPM provenance differs'):
            install_release(self.spec, self.runtime)

    def test_retries_rate_limited_public_dependency_then_checks_digest(self):
        url = 'https://example.com/pinned.jar'
        limited = HTTPError(url, 429, 'Too Many Requests', {'Retry-After': '5'}, None)
        spec = dict(url=url, sha256=hashlib.sha256(self.image).hexdigest())
        with patch('bootstrap.urllib.request.urlopen', side_effect=[limited, io.BytesIO(self.image)]) as open_url, \
             patch('bootstrap.random.uniform', return_value=0), patch('bootstrap.time.sleep') as sleep:
            path = download(spec, self.runtime / 'pinned.jar')
        self.assertEqual(path.read_bytes(), self.image)
        self.assertEqual(open_url.call_count, 2)
        sleep.assert_called_once_with(5)

    def test_requires_runtime_pass_on_the_same_revision(self):
        proof = self.manifest['targets'][0]['hosted_runtime_evidence']
        for key, value in (('passed', False), ('revision', 'b' * 40)):
            with self.subTest(key=key):
                previous = proof[key]
                proof[key] = value
                self.write_manifest()
                with self.assertRaisesRegex(ValueError, 'runtime evidence'):
                    install_release(self.spec, self.runtime)
                proof[key] = previous

    def test_rejects_image_that_differs_from_runtime_test(self):
        wrong_image = 'b' * 64
        self.spec['release']['image_sha256'] = wrong_image
        self.manifest['targets'][0]['hosted_runtime_evidence']['image_sha256'] = wrong_image
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'differs from the tested image'):
            install_release(self.spec, self.runtime)

    def test_requires_the_published_canonical_launcher(self):
        launcher = b'\x7fELF synthetic launcher fixture'
        launcher_sha = hashlib.sha256(launcher).hexdigest()
        self.spec['canonical_lookup'] = True
        self.spec['release']['launcher_sha256'] = launcher_sha
        target = self.manifest['targets'][0]
        target['provenance']['local_launcher'] = dict(file='pg-local-launcher', sha256=launcher_sha)
        with self.assertRaisesRegex(ValueError, 'regular pg-local-launcher'):
            install_release(self.spec, self.runtime)
        with tarfile.open(self.archive, 'w:gz') as archive:
            for name, data in (('ramsql', self.image), ('pg-local-launcher', launcher)):
                entry = tarfile.TarInfo(f'{self.archive.name.removesuffix(".tar.gz")}/{name}')
                entry.mode = 0o755
                entry.size = len(data)
                archive.addfile(entry, io.BytesIO(data))
        archive_sha = digest(self.archive)
        self.spec['release']['archive_sha256'] = archive_sha
        target['hosted_runtime_evidence']['archive_sha256'] = archive_sha
        target['artifacts'][0].update(sha256=archive_sha, bytes=self.archive.stat().st_size)
        self.write_manifest()
        install_release(self.spec, self.runtime)
        self.assertEqual((self.runtime / 'ramsql/bin/pg-local-launcher').read_bytes(), launcher)
        self.spec['release']['launcher_sha256'] = 'b' * 64
        with self.assertRaisesRegex(ValueError, 'differs from the release manifest'):
            install_release(self.spec, self.runtime)


class MatrixAndBankTests(unittest.TestCase):
    def test_release_mode_keeps_every_reference_engine_campaign(self):
        source_build, source_jobs = workflow_matrices({'ramsql': {'revision': 'candidate'},
                                                       'ramsql_baseline': {'revision': 'baseline'}})
        release_build, release_jobs = workflow_matrices({'ramsql': {'release': {}}})
        self.assertEqual(source_build['variant'], ['ramsql', 'ramsql-baseline'])
        self.assertEqual(release_build['variant'], ['ramsql'])
        self.assertEqual(release_jobs['include'],
                         [job for job in source_jobs['include'] if job['kind'] != 'paired'])
        self.assertEqual({job['suite'] for job in release_jobs['include'] if job['kind'] == 'live'},
                         {'size-scaling', 'sales-subset', 'sales-full'})
        self.assertEqual([(job['size_partition'], job['query_kind']) for job in release_jobs['include'] if job['suite'] == 'size-scaling'],
                         [(size, kind) for size in (100000, 1000000) for kind in ('pk', 'filter', 'topn')])

    def test_size_scaling_can_be_left_to_the_daily_run(self):
        _, jobs = workflow_matrices({'ramsql': {'release': {}}}, size_scaling=False)
        self.assertEqual([job['suite'] for job in jobs['include']], ['sales-subset', 'sales-full'])

    def test_selected_read_diagnostics_are_opt_in(self):
        pins = {'ramsql': {'release': {}}}
        _, regular = workflow_matrices(pins)
        _, extended = workflow_matrices(pins, diagnostics=True)
        self.assertEqual(len(regular['include']), 8)
        self.assertEqual(extended['include'][:8], regular['include'])
        self.assertEqual(extended['include'][8:], [
            {'suite': 'sales-subset', 'kind': 'diagnostic'},
            {'suite': 'sales-full', 'kind': 'diagnostic'},
        ])

    def test_identical_source_profile_does_not_repeat_paired_campaign(self):
        source = {'revision': 'same', 'capacity_profile': {'tables': 32}}
        builds, jobs = workflow_matrices({'ramsql': source, 'ramsql_baseline': dict(source)})
        self.assertEqual(builds['variant'], ['ramsql'])
        self.assertNotIn('paired', {job['kind'] for job in jobs['include']})
        self.assertEqual({job['suite'] for job in jobs['include'] if job['kind'] == 'live'},
                         {'size-scaling', 'sales-subset', 'sales-full'})

    def test_paired_only_dispatch_requires_distinct_pins_and_original_suite(self):
        pins = {'ramsql': {'revision': 'candidate'}, 'ramsql_baseline': {'revision': 'baseline'}, 'paired_suite': 'sales-full'}
        builds, jobs = workflow_matrices(pins, paired_only=True)
        self.assertEqual(builds['variant'], ['ramsql', 'ramsql-baseline'])
        self.assertEqual(jobs['include'], [{'suite': 'sales-full', 'kind': 'paired'}])
        with self.assertRaises(ValueError):
            workflow_matrices({'ramsql': {}}, paired_only=True)

    def test_capacity_profile_has_only_typed_build_options(self):
        self.assertEqual(source_capacity_flags({}), [])
        self.assertEqual(
            source_capacity_flags({'capacity_profile': {'tables': 32, 'columns': 9, 'text-bytes': 200}}),
            ['-Dcolumns=9', '-Dtables=32', '-Dtext-bytes=200'],
        )
        for profile in ({'columns': 256}, {'tables': True}, {'text-bytes': '200'}, {'target': 'host'}):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                source_capacity_flags({'capacity_profile': profile})

    def test_larger_catalog_keeps_original_data_banks(self):
        rows, versions = ramsql_banks('size-scaling', 32)
        self.assertEqual(rows, list(SIZES) + [1] * 26)
        self.assertEqual(versions, [size * 2 for size in SIZES] + [2] * 26)
        full_rows, full_versions = ramsql_banks('sales-full', 32)
        self.assertEqual(full_rows[:6], [5, 200, 20, 1000, 50000, 5000000])
        self.assertEqual(full_versions[5:], [5000000 + 65536] + [2] * 26)
        with self.assertRaisesRegex(ValueError, 'fewer compiled table slots'):
            ramsql_banks('sales-subset', 5)

    def test_integral_bank_profile_binds_exact_runtime_strides(self):
        spec = {'capacity_profile': {'integral-version-banks': True},
                'integral_bank_words': {'sales-full': [0, 0, 0, 0, 0, 6]}}
        self.assertEqual(source_capacity_flags(spec), ['-Dintegral-version-banks=true'])
        self.assertIsNone(integral_bank_words(spec, 'size-scaling', 6))
        self.assertEqual(integral_bank_words(spec, 'sales-full', 6), [0, 0, 0, 0, 0, 6])
        with self.assertRaises(ValueError):
            integral_bank_words(spec, 'sales-full', 5)
        with self.assertRaises(ValueError):
            source_capacity_flags({'capacity_profile': {'integral-version-banks': 1}})


if __name__ == '__main__':
    unittest.main()

"""Checksum-verified benchmark dependencies; no benchmark engine code lives here."""
import base64
import hashlib
import random
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = ROOT / '.ci-runtime'
VERSIONS = json.loads((ROOT / 'ci/versions.json').read_text())
SIZE_PARTITIONS = (100000, 1000000)
# Each size partition runs as one job per original query kind. Every case still times all three engines
# on the same VM; the split only shortens the wall clock (about 25 instead of 73 minutes per job).
QUERY_KINDS = ('pk', 'filter', 'topn')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


MAVEN_CENTRAL = 'https://repo1.maven.org/maven2/'
MAVEN_MIRROR = 'https://maven-central.storage-download.googleapis.com/maven2/'


def download(spec, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        # Many jobs of one run start together and fetch the same GitHub archives; GitHub answers
        # 429 for a while, so back off for up to about eight minutes, with jitter to spread retries.
        # Mirrors serving the same bytes (checked by sha256 below) are tried in turn, so one host's rate limit
        # does not fail the run.
        urls = [spec['url']] + spec.get('mirrors', [])
        if spec['url'].startswith(MAVEN_CENTRAL) and not spec.get('mirrors'):
            urls.append(MAVEN_MIRROR + spec['url'][len(MAVEN_CENTRAL):])
        for attempt, delay in enumerate((5, 15, 30, 60, 120, 240, None)):
            url = urls[attempt % len(urls)]
            try:
                with urllib.request.urlopen(url, timeout=120) as response:
                    target.write_bytes(response.read())
                break
            except urllib.error.HTTPError as error:
                if delay is None or error.code not in (429, 500, 502, 503, 504):
                    raise RuntimeError(f"Download of {url} failed: HTTP {error.code}") from error
                retry_after = error.headers.get('Retry-After', '')
                if retry_after.isdecimal():
                    delay = max(delay, min(120, int(retry_after)))
                time.sleep(delay + random.uniform(0, delay / 2))
    if digest(target) != spec['sha256']:
        raise ValueError(f'Checksum mismatch for {target.name}')
    return target


def workflow_matrices(versions, paired_only=False, diagnostics=False, size_scaling=True):
    candidate = versions['ramsql']
    baseline = versions.get('ramsql_baseline')
    paired = ('release' not in candidate and candidate.get('canonical_lookup') is not True and
              baseline is not None and baseline != candidate)
    builds = {'variant': ['ramsql', 'ramsql-baseline'] if paired else ['ramsql']}
    if paired_only and not paired:
        raise ValueError('Paired-only dispatch requires distinct pinned source builds')
    jobs = []
    if not paired_only:
        # Size scaling is the longest suite; the workflow schedules it once a day (or on request).
        jobs = [dict(suite='size-scaling', kind='live', size_partition=size, query_kind=query_kind)
                for size in SIZE_PARTITIONS for query_kind in QUERY_KINDS] if size_scaling else []
        jobs.extend(dict(suite=suite, kind='live') for suite in ('sales-subset', 'sales-full'))
        if diagnostics:
            jobs.extend(dict(suite=suite, kind='diagnostic') for suite in ('sales-subset', 'sales-full'))
    if paired:
        suite = versions.get('paired_suite', 'sales-subset')
        if suite not in ('sales-subset', 'sales-full'):
            raise ValueError('Paired suite must be an original sales suite')
        jobs.append(dict(suite=suite, kind='paired'))
    return builds, {'include': jobs}


def source_capacity_flags(spec):
    """Translate a pinned build profile to RAMSQL options."""
    profile = spec.get('capacity_profile')
    if profile is None:
        return []
    bounds = {'tables': (1, 65535), 'columns': (1, 255), 'text-bytes': (1, 65535)}
    if not isinstance(profile, dict) or not profile or not profile.keys() <= bounds.keys() | {'integral-version-banks'}:
        raise ValueError('Invalid RAMSQL source capacity profile')
    flags = []
    for name, value in sorted(profile.items()):
        if name == 'integral-version-banks':
            if type(value) is not bool:
                raise ValueError('Integral version banks require a boolean build option')
            flags.append(f'-D{name}={str(value).lower()}')
            continue
        low, high = bounds[name]
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f'Invalid RAMSQL source capacity: {name}')
        flags.append(f'-D{name}={value}')
    return flags


def source_read_cache_bytes(spec):
    size = spec.get('read_cache_bytes', 0)
    if type(size) is not int or not 0 <= size < 2**64:
        raise ValueError('Invalid pinned RAMSQL read cache request')
    return size


def published_dependency_digest(spec, directory, provenance):
    expected = spec.get('dependency_manifest_sha256')
    if expected is None:
        return None
    revision = spec['revision']
    if spec.get('url') != f'https://github.com/SB0LTD/ramsql/archive/{revision}.tar.gz':
        raise ValueError('Published RAMSQL source archive must match its release revision')
    source = download(spec, directory / 'ramsql-source.tar.gz')
    with tarfile.open(source, mode='r:gz') as contents:
        name = f'ramsql-{revision}/build.sig.zon'
        members = [member for member in contents.getmembers() if member.name == name]
        if len(members) != 1 or not members[0].isreg():
            raise ValueError('Pinned RAMSQL source must have one regular build.sig.zon')
        with contents.extractfile(members[0]) as stream:
            manifest = stream.read()
    measured = hashlib.sha256(manifest).hexdigest()
    if measured != expected:
        raise ValueError('RAMSQL dependency manifest differs from the source pin')
    match = re.search(rb'\.zpm\s*=\s*\.\{\s*\.url\s*=\s*"([^"]+)"\s*,\s*\.hash\s*=\s*"([a-f0-9]{64})"', manifest)
    if match is None or provenance.get('zpm') != dict(archive=match[1].decode('ascii'), sha256=match[2].decode('ascii')):
        raise ValueError('Published RAMSQL ZPM provenance differs from build.sig.zon')
    return measured


def install_release(spec, runtime):
    """Install only the qualified Linux binary from the pinned release archive."""
    release = spec['release']
    revision, tag, version = spec['revision'], release['tag'], release['version']
    if not re.fullmatch(r'[a-f0-9]{40}', revision):
        raise ValueError('Published RAMSQL revision must be a full commit SHA')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', tag) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', version):
        raise ValueError('Invalid release tag or version')
    for key in ('manifest_sha256', 'archive_sha256', 'image_sha256'):
        if not re.fullmatch(r'[a-f0-9]{64}', release[key]):
            raise ValueError(f'Invalid published RAMSQL {key}')
    target = 'x86_64-linux'
    prefix = f'ramsql-{version}-{target}'
    filename = prefix + '.tar.gz'
    base = f'https://github.com/SB0LTD/ramsql/releases/download/{tag}/'
    manifest_path = download(
        dict(url=base + 'release-manifest.json', sha256=release['manifest_sha256']),
        runtime / 'published' / tag / 'release-manifest.json',
    )
    manifest = json.loads(manifest_path.read_text(encoding='utf8'))
    if (manifest['schema'], manifest['project'], manifest['revision'], manifest['version']) != (1, 'ramsql', revision, version):
        raise ValueError('Published RAMSQL manifest identity differs from its pin')
    records = [record for record in manifest['targets'] if record['target'] == target]
    if len(records) != 1:
        raise ValueError('Published RAMSQL Linux target must appear exactly once')
    record = records[0]
    archives = [asset for asset in record['artifacts'] if asset['file'] == filename]
    proof = record['hosted_runtime_evidence']
    if (record['revision'] != revision or record['version'] != version or len(archives) != 1 or
            archives[0]['sha256'] != release['archive_sha256'] or proof['passed'] is not True or
            proof['image_sha256'] != release['image_sha256'] or
            (proof['target'], proof['revision'], proof['version'], proof['archive'], proof['archive_sha256']) !=
            (target, revision, version, filename, release['archive_sha256'])):
        raise ValueError('Published RAMSQL archive is missing matching hosted runtime evidence')
    archive = download(dict(url=base + filename, sha256=release['archive_sha256']), manifest_path.parent / filename)
    if archive.stat().st_size != archives[0]['bytes']:
        raise ValueError('Published RAMSQL archive size differs from its manifest')
    launcher = None
    with tarfile.open(archive, mode='r:gz') as contents:
        def executable(name, *, require_mode=False):
            members = [member for member in contents.getmembers() if member.name == f'{prefix}/{name}']
            if (len(members) != 1 or not members[0].isreg() or
                    (require_mode and not members[0].mode & 0o111)):
                raise ValueError(f'Published RAMSQL archive must have one regular {name}')
            with contents.extractfile(members[0]) as stream:
                return stream.read()

        image = executable('ramsql')
        if spec.get('canonical_lookup') is True:
            launcher = executable('pg-local-launcher', require_mode=True)
            launcher_sha256 = hashlib.sha256(launcher).hexdigest()
            expected = dict(file='pg-local-launcher', sha256=launcher_sha256)
            if (not launcher.startswith(b'\x7fELF') or launcher_sha256 != release['launcher_sha256'] or
                    record['provenance'].get('local_launcher') != expected):
                raise ValueError('Canonical launcher differs from the release manifest and pin')
    image_sha256 = hashlib.sha256(image).hexdigest()
    if not image.startswith(b'\x7fELF') or image_sha256 != proof['image_sha256']:
        raise ValueError('Published RAMSQL binary differs from the tested image')
    dependency_digest = published_dependency_digest(spec, manifest_path.parent, record['provenance'])
    binary = runtime / 'ramsql/bin/ramsql'
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_bytes(image)
    binary.chmod(0o755)
    if launcher is not None:
        path = binary.with_name('pg-local-launcher')
        path.write_bytes(launcher)
        path.chmod(0o755)
    provenance = dict(source=spec, binary_sha256=image_sha256, published_runtime=proof,
                      toolchain=record['provenance']['toolchain'], capabilities=record['provenance']['capabilities'])
    if dependency_digest is not None:
        provenance['dependency_manifest_sha256'] = dependency_digest
    (runtime / 'ramsql-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf8')


def main():
    if sys.argv[1] == 'workflow-matrices':
        build, benchmark = workflow_matrices(VERSIONS, paired_only=os.environ.get('PAIRED_ONLY') == 'true',
                                             diagnostics=os.environ.get('DIAGNOSTICS') == 'true',
                                             size_scaling=os.environ.get('SIZE_SCALING', 'true') == 'true')
        print('build=' + json.dumps(build, separators=(',', ':')))
        print('benchmark=' + json.dumps(benchmark, separators=(',', ':')))
        print('canonical=' + json.dumps(VERSIONS['ramsql'].get('canonical_lookup') is True))
        print('size_scaling=' + json.dumps(os.environ.get('SIZE_SCALING', 'true') == 'true'))
        return
    RUNTIME.mkdir(exist_ok=True)
    if sys.argv[1] in ('ramsql', 'ramsql-baseline'):
        runtime = RUNTIME if sys.argv[1] == 'ramsql' else RUNTIME / 'baseline-build'
        runtime.mkdir(exist_ok=True)
        spec = VERSIONS['ramsql' if sys.argv[1] == 'ramsql' else 'ramsql_baseline']
        if 'release' in spec:
            install_release(spec, runtime)
            return
        source = download(spec, runtime / 'ramsql-source.tar.gz')
        sdk = download(spec.get('sig', VERSIONS['sig']), runtime / 'sig.tar.xz')
        for archive, name in [(source, 'source'), (sdk, 'sdk')]:
            folder = runtime / name
            folder.mkdir(exist_ok=False)
            with tarfile.open(archive) as contents:
                contents.extractall(folder, filter='data')
        compiler = next((runtime / 'sdk').rglob('bin/sig'))
        library = compiler.parent.parent / 'lib'
        checkout = next((runtime / 'source').iterdir())
        manifest_digest = digest(checkout / 'build.sig.zon')
        if 'dependency_manifest_sha256' in spec and manifest_digest != spec['dependency_manifest_sha256']:
            raise ValueError('RAMSQL dependency manifest differs from the source pin')
        # Use the product's exact published no-libc runtime preparation, not
        # the older SDK runtime that requires libc and disables native workers.
        prepared = runtime / 'prepared-runtime'
        subprocess.run([sys.executable, str(checkout / 'tools/prepare_sig_runtime.py'),
                        '--installed-lib', str(library), '--output', str(prepared)], cwd=checkout, check=True)
        library = prepared / 'lib'
        env = dict(os.environ, SIG_LIB_DIR=str(library))
        build_arguments = ['build', '-Doptimize=ReleaseFast', '-Dtarget=x86_64-linux-musl', '-Dlink-libc=false'] + source_capacity_flags(spec)
        subprocess.run([str(compiler), *build_arguments, '--prefix', str(runtime / 'ramsql')], cwd=checkout, env=env, check=True)
        binary = runtime / 'ramsql/bin/ramsql'
        if spec.get('canonical_lookup') is True:
            # This source build uses the same isolated lookup transport as the
            # qualified release. The original launcher and image remain pinned.
            launcher_source = spec['launcher_source']
            if launcher_source.get('canonical_lookup') is not True:
                raise ValueError('Canonical source build requires a qualified launcher')
            launcher_runtime = runtime / 'qualified-launcher'
            install_release(launcher_source, launcher_runtime)
            launcher = launcher_runtime / 'ramsql/bin/pg-local-launcher'
            destination = binary.with_name(launcher.name)
            destination.write_bytes(launcher.read_bytes())
            destination.chmod(0o755)
        capabilities = json.loads(subprocess.check_output([str(binary), '--capabilities']))
        for name, expected in spec.get('capacity_profile', {}).items():
            if capabilities[name.replace('-', '_')] != expected:
                raise ValueError(f'RAMSQL executable capacity differs from its pin: {name}')
        (runtime / 'ramsql-provenance.json').write_text(json.dumps(dict(
            source=spec, toolchain=spec.get('sig', VERSIONS['sig']), binary_sha256=digest(binary),
            dependency_manifest_sha256=manifest_digest,
            runtime_preparation=json.loads((prepared / 'runtime-preparation.json').read_text()),
            capabilities=capabilities,
            build_arguments=build_arguments), indent=2) + '\n')
    elif sys.argv[1] in ('dependencies', 'postgres-dependency'):
        drivers = ROOT / 'drivers'
        drivers.mkdir(exist_ok=True)
        download(VERSIONS['postgres_jdbc'], drivers / 'postgresql-42.7.4.jar')
        dotnet = None
        if sys.argv[1] == 'dependencies':
            encoded = ''.join(os.environ.get(f'IRDB_JDBC_PART_{index}', '') for index in range(1, 6))
            if not encoded:
                raise ValueError('The supplied IRDB driver must be configured in the five private repository secrets; no synthetic IRDB results are allowed')
            jar = drivers / 'jirdb-2025-02-02.jar'
            jar.write_bytes(base64.b64decode(encoded, validate=True))
            if digest(jar) != VERSIONS['irdb_jdbc_sha256']:
                raise ValueError('Private IRDB client checksum mismatch')
            download(VERSIONS['fastutil'], drivers / 'fastutil-8.5.15.jar')
            archive = download(VERSIONS['irdb'], RUNTIME / 'irdb.zip')
            with zipfile.ZipFile(archive) as contents:
                for member in contents.infolist():
                    target = (RUNTIME / 'irdb' / member.filename).resolve()
                    if not target.is_relative_to((RUNTIME / 'irdb').resolve()):
                        raise ValueError('Unsafe server archive path')
                contents.extractall(RUNTIME / 'irdb')
            dotnet = subprocess.check_output(['dotnet', '--info'], text=True)
            # The analytical references of the cache-proof comparison (DuckDB embedded, ClickHouse in Docker).
            for spec in (VERSIONS['duckdb']['jdbc'], VERSIONS['clickhouse_jdbc'], *VERSIONS['clickhouse_jdbc']['requires']):
                download(spec, drivers / spec['url'].rsplit('/', 1)[1])
            subprocess.run([sys.executable, str(ROOT / 'ci/docker_pull.py'), VERSIONS['clickhouse_image']], check=True)
        subprocess.run([sys.executable, str(ROOT / 'ci/docker_pull.py'), VERSIONS['postgres_image']], check=True)
        image = json.loads(subprocess.check_output(['docker', 'image', 'inspect', VERSIONS['postgres_image']]))[0]
        (RUNTIME / 'dependencies.json').write_text(json.dumps(dict(
            versions=VERSIONS, postgres_image_id=image['Id'], postgres_image_digests=image['RepoDigests'],
            java=subprocess.check_output(['java', '-version'], stderr=subprocess.STDOUT, text=True),
            dotnet=dotnet), indent=2) + '\n')
    else:
        raise ValueError('Expected ramsql, ramsql-baseline, dependencies or postgres-dependency')


if __name__ == '__main__':
    main()

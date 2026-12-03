"""Build the pinned Linux transport from the merged ZPM source."""

import json
import subprocess
import tarfile

from bootstrap import RUNTIME, VERSIONS, digest, download


def main():
    transport = VERSIONS['socket_redirection']
    output = RUNTIME / 'loopback'
    output.mkdir()
    source = RUNTIME / 'loopback-source'
    sdk = RUNTIME / 'loopback-sdk'
    with tarfile.open(download(transport, RUNTIME / 'loopback-zpm.tar.gz')) as archive:
        archive.extractall(source, filter='data')
    with tarfile.open(download(VERSIONS['sig'], RUNTIME / 'loopback-sig.tar.xz')) as archive:
        archive.extractall(sdk, filter='data')
    zpm, = (path for path in source.iterdir() if path.is_dir())
    prefix, = (path for path in sdk.iterdir() if (path / 'lib/std/std.sig').is_file())
    compiler = prefix / 'bin/sig'
    if not compiler.is_file():
        compiler = prefix / 'bin/Sig'
    if zpm.name != f"zpm-{transport['revision']}":
        raise ValueError('Unexpected ZPM archive revision')
    compiler.chmod(0o755)
    library = prefix / 'lib'
    binary = output / 'tcp-loopback-probe'
    # Benchmark runners can have different CPU models from the build runner.
    subprocess.run([
        str(compiler), 'build-exe', '--Sig-lib-dir', str(library),
        '-target', 'x86_64-linux-musl', '-mcpu=baseline', '-O', 'ReleaseFast',
        '--dep', 'tcp_loopback',
        '-Mroot=tools/tcp_loopback_probe.sig',
        '-Mtcp_loopback=src/platform/tcp_loopback_linux.sig',
        f'-femit-bin={binary}',
    ], cwd=zpm, check=True)
    (output / 'transport-provenance.json').write_text(json.dumps(
        dict(source=transport, sha256=digest(binary)), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()

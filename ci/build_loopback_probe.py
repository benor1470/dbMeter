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
    subprocess.run([str(compiler), 'build', 'tcp-loopback-probe', '-Doptimize=ReleaseFast',
                    '--Sig-lib-dir', str(library), '--prefix', str(output)], cwd=zpm, check=True)
    (output / 'bin/tcp-loopback-probe').rename(binary)
    (output / 'transport-provenance.json').write_text(json.dumps(
        dict(source=transport, sha256=digest(binary)), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()

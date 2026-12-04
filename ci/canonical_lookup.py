"""Start the pinned same-host PostgreSQL reader and collect its counters."""
from array import array
from contextlib import contextmanager
import json
import mmap
import os
import socket
import struct
import subprocess
import sys
import tarfile

from bootstrap import RUNTIME, VERSIONS, digest, download
from loopback_transport import isolated_cgroup


FLOW_BYTES = 72
DIRECT_OFFSET = 64
PORTS = 1 << 16


def build():
    pin = VERSIONS['canonical_lookup']
    directory = RUNTIME / 'canonical-source'
    with tarfile.open(download(pin, RUNTIME / 'canonical-zpm.tar.gz')) as archive:
        archive.extractall(directory, filter='data')
    zpm = directory / ('zpm-' + pin['revision'])
    compiler, = (RUNTIME / 'sdk').rglob('bin/sig')
    prepared = RUNTIME / 'prepared-runtime/lib'
    output = RUNTIME / 'canonical-launcher'
    subprocess.run(['bash', zpm / 'tools/build-pg-local.sh', compiler, output],
                   env=dict(os.environ, SIG_LIB_DIR=str(prepared)), check=True)
    launcher = output / 'pg-local-launcher'
    (output / 'provenance.json').write_text(json.dumps(
        dict(source=pin, sha256=digest(launcher)), indent=2) + '\n')


@contextmanager
def attachment(port, size, path):
    directory = RUNTIME / 'canonical-launcher'
    launcher = directory / 'pg-local-launcher'
    observed = dict(source=VERSIONS['canonical_lookup'], sha256=digest(launcher))
    if observed != json.loads((directory / 'provenance.json').read_text()):
        raise ValueError('The canonical launcher differs from its qualified build')
    observed.update(port=port, arena_bytes=size, log=path.name)
    receiver, writer = socket.socketpair()
    with isolated_cgroup() as group, receiver, writer, path.open('wb') as log, subprocess.Popen(
        ['sudo', '-n', launcher, group, str(port), str(size)],
        stdin=subprocess.PIPE, stdout=writer, stderr=log,
    ) as child:
        observed['cgroup'] = '/' + group.name
        writer.close()
        receiver.settimeout(20)
        descriptors = []
        try:
            width = 2 * array('i').itemsize
            marker, controls, flags, _ = receiver.recvmsg(32, socket.CMSG_SPACE(width), socket.MSG_CMSG_CLOEXEC)
            for level, kind, payload in controls:
                if (level, kind) == (socket.SOL_SOCKET, socket.SCM_RIGHTS):
                    descriptors.extend(array('i', payload))
            if marker != b'ready\n' or flags & socket.MSG_CTRUNC or len(descriptors) != 2:
                raise RuntimeError(f'Canonical lookup maps did not attach. See {path}')
            with mmap.mmap(descriptors[1], PORTS * FLOW_BYTES, access=mmap.ACCESS_READ) as flows:
                try:
                    yield tuple(descriptors), observed
                finally:
                    counts = [struct.unpack_from('=Q', flows, offset)[0]
                              for offset in range(DIRECT_OFFSET, len(flows), FLOW_BYTES)]
                    observed.update(direct_replies=sum(counts), direct_sockets=sum(count > 0 for count in counts))
        finally:
            for fd in descriptors:
                os.close(fd)
            child.stdin.close()
            if child.wait(timeout=15):
                raise RuntimeError(f'Canonical lookup launcher failed. See {path}')


if __name__ == '__main__':
    if sys.argv[1:] != ['build']:
        raise SystemExit('Expected canonical_lookup.py build')
    build()

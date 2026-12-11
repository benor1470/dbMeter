"""Attach the published PostgreSQL launcher in an isolated benchmark cgroup."""
from array import array
from contextlib import contextmanager
import mmap
import os
import socket
import struct
import subprocess

from bootstrap import VERSIONS, digest
from loopback_transport import isolated_cgroup

FLOW_BYTES = 72
DIRECT_OFFSET = 64
PORTS = 1 << 16


@contextmanager
def attachment(launcher, port, size, path, pinned=True):
    """pinned=False only for diagnostics (ci/pk_probe.py): the launcher built with the probe's source."""
    if pinned:
        source = VERSIONS['ramsql']
        release = source if 'release' in source else source['launcher_source']
        pin = release['release']['launcher_sha256']
        if digest(launcher) != pin:
            raise ValueError('Canonical launcher differs from the pinned release')
    else:
        pin = digest(launcher)
    launcher.chmod(0o755)
    observed = dict(launcher_sha256=pin, port=port, arena_bytes=size, log=path.name)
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
                raise RuntimeError(f'Published canonical launcher failed. See {path}')

"""Run the unchanged focused gate with scoped Linux socket redirection."""

import argparse
from contextlib import contextmanager
import json
from pathlib import Path

from bootstrap import VERSIONS, digest, source_read_cache_bytes
from live_benchmark import Campaign, PROFILES, QUERY_KINDS, SIZE_PARTITIONS, focused_lookup_case
from loopback_transport import attachment, isolated_cgroup, membership, verify


class LoopbackCampaign(Campaign):
    def __init__(self, probe, suite, profile, size_partition=None, lookup_clients=None, query_kind=None):
        source = VERSIONS['ramsql']
        if source_read_cache_bytes(source) != 0 or source.get('reactor_cpu_locality') is not True:
            raise ValueError('This candidate requires the CPU-locality release with the read cache off')
        self.probe = probe.resolve(strict=True)
        self.probe.chmod(0o755)
        super().__init__(suite, profile, size_partition, query_kind=query_kind)
        if self.ramsql_source != source or digest(self.binary) != source['release']['image_sha256']:
            raise ValueError('This candidate requires the published RAMSQL executable')
        if lookup_clients is not None:
            name, clients = focused_lookup_case(suite, profile, size_partition, lookup_clients)
            self.cases = [(name, clients)]
            self.report.update(lookup_clients=clients, expected_cases=[f'{name}/{clients}'])
        probe_sha256 = digest(self.probe)
        pin = VERSIONS.get('socket_redirection')
        if pin is not None:
            manifest = json.loads(self.probe.with_name('transport-provenance.json').read_text())
            if manifest != dict(source=pin, sha256=probe_sha256) or pin['mode'] != 'duplex':
                raise ValueError('Socket probe differs from the pinned build artifact')
        self.transport = dict(mode='duplex', source=pin, probe_sha256=probe_sha256, sessions=[])
        self.report['socket_redirection'] = self.transport
        self.save()

    @contextmanager
    def running(self, engine):
        if engine != 'ramsql':
            with super().running(engine) as child:
                yield child
            return
        port = self.port[engine]
        sessions = self.transport['sessions']
        with isolated_cgroup() as group:
            if not sessions:
                self.transport['wire'] = verify(self.probe, group, port, ('duplex',), self.out)
                self.save()
            log = self.out / f'socket-redirection-{len(sessions) + 1}.log'
            with attachment(self.probe, group, port, 'duplex', log):
                with super().running(engine) as child:
                    scope = membership(child.pid)
                    if scope != f'/{group.name}':
                        raise RuntimeError('The RAMSQL listener escaped the socket-redirection cgroup')
                    yield child
            sessions.append(dict(port=port, cgroup=scope, attachment_log=log.name))
            self.save()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('probe', type=Path)
    parser.add_argument('--suite', required=True, choices=('size-scaling', 'sales-subset', 'sales-full'))
    parser.add_argument('--profile', required=True, choices=PROFILES)
    parser.add_argument('--size-partition', type=int, choices=SIZE_PARTITIONS)
    parser.add_argument('--lookup-clients', type=int, choices=(1, 8))
    parser.add_argument('--query-kind', choices=QUERY_KINDS)
    args = parser.parse_args()
    campaign = LoopbackCampaign(args.probe, args.suite, args.profile, args.size_partition, args.lookup_clients, args.query_kind)
    try:
        campaign.run()
    except BaseException as error:
        campaign.report['error'] = type(error).__name__ + ': ' + str(error)
        campaign.save()
        raise


if __name__ == '__main__':
    main()

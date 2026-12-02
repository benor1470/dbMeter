"""Run the unchanged focused gate with scoped Linux socket redirection."""

import argparse
from contextlib import contextmanager
from pathlib import Path

from bootstrap import VERSIONS, digest, source_read_cache_bytes
from live_benchmark import Campaign, focused_lookup_case
from loopback_transport import attachment, isolated_cgroup, membership, verify


class LoopbackCampaign(Campaign):
    def __init__(self, probe, rows):
        source = VERSIONS['ramsql']
        if source_read_cache_bytes(source) != 0 or source.get('reactor_cpu_locality') is not True:
            raise ValueError('This candidate requires the CPU-locality release with the read cache off')
        self.probe = probe.resolve(strict=True)
        super().__init__('size-scaling', 'qualification', rows)
        if self.ramsql_source != source or digest(self.binary) != source['release']['image_sha256']:
            raise ValueError('This candidate requires the published RAMSQL executable')
        lookup = focused_lookup_case(self.suite, self.profile, rows, 8)
        self.cases = [lookup]
        self.transport = dict(mode='duplex', probe_sha256=digest(self.probe), sessions=[])
        self.report.update(lookup_clients=8, expected_cases=[f'{lookup[0]}/{lookup[1]}'],
                           socket_redirection=self.transport)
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

    def run(self):
        super().run()
        if self.report.get('completed') and len(self.transport['sessions']) != 1 + self.policy['trials']:
            raise RuntimeError('Missing socket-redirection evidence for a RAMSQL session')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('probe', type=Path)
    parser.add_argument('rows', type=int, choices=(100_000, 1_000_000))
    args = parser.parse_args()
    campaign = LoopbackCampaign(args.probe, args.rows)
    try:
        campaign.run()
    except BaseException as error:
        campaign.report['error'] = type(error).__name__ + ': ' + str(error)
        campaign.save()
        raise


if __name__ == '__main__':
    main()

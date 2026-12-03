"""Run the unchanged focused gate with scoped Linux socket redirection."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import statistics
from time import monotonic, sleep

from bootstrap import VERSIONS, digest, source_read_cache_bytes
from evidence import read_run
from live_benchmark import Campaign, PROFILES, SIZE_PARTITIONS, focused_lookup_case
from loopback_transport import attachment, isolated_cgroup, membership, verify


class LoopbackCampaign(Campaign):
    def __init__(self, probe, suite, profile, size_partition=None, lookup_clients=None):
        source = VERSIONS['ramsql']
        if source_read_cache_bytes(source) != 0 or source.get('reactor_cpu_locality') is not True:
            raise ValueError('This campaign requires CPU locality with the read cache off')
        self.probe = probe.resolve(strict=True)
        self.probe.chmod(0o755)
        super().__init__(suite, profile, size_partition)
        if self.ramsql_source != source:
            raise ValueError('RAMSQL executable provenance differs from the configured source')
        if source.get('release') and digest(self.binary) != source['release']['image_sha256']:
            raise ValueError('Executable differs from the published RAMSQL pin')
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
        self.compare_readiness = source.get('tcp_receive_completion') is True
        if self.compare_readiness:
            if (suite, profile, size_partition, lookup_clients) != ('size-scaling', 'qualification', 100000, 8):
                raise ValueError('Posted receive qualification covers the original 100K lookup with eight clients')
            self.control_out = self.out / 'readiness-control'
            self.control_out.mkdir()
            self.control = dict(suite=suite, profile=profile, policy=self.policy, runs=[], commands=[],
                                ci=self.report['ci'], binary_sha256=self.ram_provenance['binary_sha256'])
            self.control_transport = dict(self.transport, sessions=[])
            self.control['socket_redirection'] = self.control_transport
        self.save()

    def run_engine_trial(self, engine, trial):
        if engine != 'ramsql' or not self.compare_readiness:
            return super().run_engine_trial(engine, trial)
        for posted in ((True, False) if trial % 2 == 0 else (False, True)):
            if posted:
                super().run_engine_trial(engine, trial)
                continue
            saved = self.out, self.report, self.transport, self.ramsql_source
            self.out, self.report, self.transport = self.control_out, self.control, self.control_transport
            self.ramsql_source = dict(self.ramsql_source, tcp_receive_completion=False)
            try:
                super().run_engine_trial(engine, trial)
            finally:
                self.out, self.report, self.transport, self.ramsql_source = saved

    def record_transport_comparison(self):
        if not self.compare_readiness:
            return
        runs = [r for r in self.report['runs'] if r['engine'] == 'ramsql']
        if len(runs) != self.policy['trials'] or len(runs) != len(self.control['runs']):
            raise ValueError('Missing paired original-duration RAMSQL windows')
        expected = min(8, len(os.sched_getaffinity(0)))
        for proof, count, instances in ((self.transport, expected, len(runs) + 1),
                                        (self.control_transport, 0, len(runs))):
            rings = [session['receive_rings'] for session in proof['sessions']]
            if rings != [count] * instances:
                raise ValueError('The candidate and control did not run with their expected receive rings')
        pairs = []
        for posted, readiness in zip(runs, self.control['runs'], strict=True):
            if posted['trial'] != readiness['trial'] or posted['case'] != readiness['case']:
                raise ValueError('Mismatched case or trial in the readiness comparison')
            pairs.append(dict(trial=posted['trial'], posted=read_run(self.out, self.report, posted),
                              readiness=read_run(self.control_out, self.control, readiness)))
        ratios = [pair['posted']['qps'] / pair['readiness']['qps'] for pair in pairs]
        median = statistics.median(ratios)
        comparison = dict(pairs=pairs, paired_ratios=ratios, median_paired_ratio=median,
                          binary_sha256=self.ram_provenance['binary_sha256'],
                          significant=median >= 1.05 and min(ratios) > 1)
        (self.out / 'delivery-comparison.json').write_text(json.dumps(comparison, indent=2) + '\n')
        print(json.dumps(comparison, indent=2), flush=True)

    @staticmethod
    def receive_rings(child, expected):
        deadline = monotonic() + 5
        while True:
            count = 0
            for fd in Path(f'/proc/{child.pid}/fd').iterdir():
                try:
                    count += os.readlink(fd) == 'anon_inode:[io_uring]'
                except FileNotFoundError:
                    continue
            if count == expected:
                return count
            if child.poll() is not None or monotonic() >= deadline:
                raise RuntimeError(f'RAMSQL opened {count} receive rings; expected {expected}')
            sleep(.01)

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
                    expected = min(8, len(os.sched_getaffinity(0))) if self.ramsql_source.get('tcp_receive_completion') else 0
                    rings = self.receive_rings(child, expected) if self.compare_readiness else None
                    yield child
            sessions.append(dict(port=port, cgroup=scope, attachment_log=log.name, receive_rings=rings))
            self.save()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('probe', type=Path)
    parser.add_argument('--suite', required=True, choices=('size-scaling', 'sales-subset', 'sales-full'))
    parser.add_argument('--profile', required=True, choices=PROFILES)
    parser.add_argument('--size-partition', type=int, choices=SIZE_PARTITIONS)
    parser.add_argument('--lookup-clients', type=int, choices=(1, 8))
    args = parser.parse_args()
    campaign = LoopbackCampaign(args.probe, args.suite, args.profile, args.size_partition, args.lookup_clients)
    try:
        campaign.run()
        campaign.record_transport_comparison()
    except BaseException as error:
        campaign.report['error'] = type(error).__name__ + ': ' + str(error)
        campaign.save()
        raise


if __name__ == '__main__':
    main()

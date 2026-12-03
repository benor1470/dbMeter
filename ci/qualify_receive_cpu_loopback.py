"""Run the unchanged focused gate with scoped Linux socket redirection."""

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import statistics
import sys

from bootstrap import RUNTIME, VERSIONS, digest, source_read_cache_bytes
from evidence import read_run
from live_benchmark import ROOT, Campaign, PROFILES, SIZES, SIZE_PARTITIONS, focused_lookup_case, original_inputs
from loopback_transport import attachment, isolated_cgroup, membership, verify


class LoopbackCampaign(Campaign):
    def __init__(self, probe, suite, profile, size_partition=None, lookup_clients=None):
        source = VERSIONS['ramsql']
        self.single_worker = source.get('single_worker_diagnostic') is True
        if source_read_cache_bytes(source) != 0 or (not self.single_worker and source.get('reactor_cpu_locality') is not True):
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
        self.compare_dispatch = source.get('compare_published_dispatch') is True
        if self.compare_dispatch:
            if (suite, profile, size_partition, lookup_clients) != ('size-scaling', 'qualification', 100000, 8):
                raise ValueError('Dispatch qualification covers the original 100K lookup with eight clients')
            baseline = RUNTIME / 'baseline-build'
            self.control_binary = (baseline / 'ramsql/bin/ramsql').resolve(strict=True)
            self.control_provenance = json.loads((baseline / 'ramsql-provenance.json').read_text())
            self.control_source = VERSIONS['ramsql_baseline']
            control_hash = digest(self.control_binary)
            if (self.control_provenance['source'] != self.control_source or
                    self.control_provenance['binary_sha256'] != control_hash or
                    self.control_source['release']['image_sha256'] != control_hash):
                raise ValueError('Readiness control differs from the published release')
            self.control_out = self.out / 'default-dispatch-control'
            self.control_out.mkdir()
            self.control = dict(suite=suite, profile=profile, policy=self.policy, runs=[], commands=[],
                                ci=self.report['ci'], ramsql=self.control_provenance)
            self.control_transport = dict(self.transport, sessions=[])
            self.control['socket_redirection'] = self.control_transport
        self.save()

    def run(self):
        if not self.single_worker:
            return super().run()
        if self.command('original-generator', [sys.executable, '-I', str(self.folder / 'gen.py')]):
            raise RuntimeError('Original generator failed')
        self.prepare_configs()
        self.data_files = [ROOT / f'build/size-scaling/ramsql_load_t_{size}.sql' for size in SIZES]
        self.check_engine('ramsql')
        if not self.report['checks']['ramsql'] or not self.report['ramsql_capability_probes_passed']:
            raise RuntimeError('Original RAMSQL correctness failed')
        self.report['original_input_sha256'] = original_inputs()
        for trial in range(self.policy['trials']):
            self.run_engine_trial('ramsql', trial)
        self.report['completed'] = True
        self.save()

    def run_engine_trial(self, engine, trial):
        if engine != 'ramsql' or not self.compare_dispatch:
            return super().run_engine_trial(engine, trial)
        for direct in ((True, False) if trial % 2 == 0 else (False, True)):
            if direct:
                super().run_engine_trial(engine, trial)
                continue
            saved = self.out, self.report, self.transport, self.ramsql_source, self.binary
            self.out, self.report, self.transport = self.control_out, self.control, self.control_transport
            self.ramsql_source, self.binary = self.control_source, self.control_binary
            try:
                super().run_engine_trial(engine, trial)
            finally:
                self.out, self.report, self.transport, self.ramsql_source, self.binary = saved

    def record_transport_comparison(self):
        if not self.compare_dispatch:
            return
        runs = [r for r in self.report['runs'] if r['engine'] == 'ramsql']
        if len(runs) != self.policy['trials'] or len(runs) != len(self.control['runs']):
            raise ValueError('Missing paired original-duration RAMSQL windows')
        if self.report['ramsql_server_arguments'] != self.control['ramsql_server_arguments']:
            raise ValueError('The candidate and release control ran with different server arguments')
        pairs = []
        for candidate, control in zip(runs, self.control['runs'], strict=True):
            if candidate['trial'] != control['trial'] or candidate['case'] != control['case']:
                raise ValueError('Mismatched case or trial in the dispatcher comparison')
            pairs.append(dict(trial=candidate['trial'], candidate=read_run(self.out, self.report, candidate),
                              control=read_run(self.control_out, self.control, control)))
        ratios = [pair['candidate']['qps'] / pair['control']['qps'] for pair in pairs]
        median = statistics.median(ratios)
        comparison = dict(pairs=pairs, paired_ratios=ratios, median_paired_ratio=median,
                          binary_sha256=self.ram_provenance['binary_sha256'],
                          control_sha256=self.control_provenance['binary_sha256'],
                          significant=median >= 1.05 and min(ratios) > 1)
        (self.out / 'delivery-comparison.json').write_text(json.dumps(comparison, indent=2) + '\n')
        print(json.dumps(comparison, indent=2), flush=True)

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

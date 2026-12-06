"""Same-host IRDB tuning and workload sensitivity for the published RamSQL binary."""
import argparse
import json
import os
from statistics import median
import subprocess

from bootstrap import RUNTIME, VERSIONS, digest
from production_benchmark import ProductionCampaign


WORKLOADS = {
    'lookup': ('service', ('customer_lookup',)),
    'drilldown': ('analytics', ('q16_store_drilldown',)),
    'indexed': ('analytics', ('q16_store_drilldown',)),
    'ramsql-layout': ('analytics', ('q16_store_drilldown',)),
    'rollups': ('analytics', ('q03_top_products', 'q04_segment_country_discount', 'q14_brand_weekend')),
    'subqueries': ('analytics', ('q05_above_avg_customers', 'q06_nested_in', 'q09_store_month_stats')),
    'repeated': ('analytics', ('q03_top_products', 'q04_segment_country_discount', 'q09_store_month_stats')),
}
SETTINGS = {
    'irdb-reviewer': 'nocache=true\nQuerycache=false\nLogAll=false\n',
    'irdb-subquery': 'nocache=false\nQuerycache=false\nLogAll=false\n',
    'irdb-result-cache': 'nocache=false\nQuerycache=true\nQuerycache_timeout=20\nLogAll=false\n',
}
POLICY = dict(trials=2, ramp=3, warmup=8, seconds=30, rows=2000000)
WORKLOADS.update({f'paired-{workload}': WORKLOADS[workload] for workload in ('rollups', 'subqueries')})
WORKLOADS['paired-categories'] = ('analytics', ('q04_segment_country_discount',))
WORKLOADS['paired-repeated'] = ('analytics', ('q03_top_products', 'q04_segment_country_discount', 'q05_above_avg_customers', 'q09_store_month_stats'))
WORKLOADS['paired-retail'] = ('analytics', None)
WORKLOADS['paired-cache-proof'] = ('analytics', ('q05_above_avg_customers', 'q09_store_month_stats'))
WORKLOADS['paired-pivot'] = ('analytics', ('q02_category_pivot', 'q08_cross_join_grid'))
WORKLOADS['paired-star-period'] = ('analytics', ('p01_region_quarter_month',))


class Sensitivity(ProductionCampaign):
    def __init__(self, case, *, candidate_only=False):
        workload, scenarios = WORKLOADS[case]
        super().__init__(workload, 'standard', [1, 8])
        self.case = case
        if scenarios is not None:
            self.scenarios = scenarios
        self.policy = dict(POLICY, seconds=60) if case == 'paired-retail' else POLICY
        self.variant = 'irdb-reviewer'
        self.paired = case.startswith('paired-')
        self.published = self.binary
        self.variants = {'ramsql': 'ramsql', 'postgres': 'postgres', **{name: 'irdb' for name in SETTINGS}}
        if case in ('indexed', 'ramsql-layout'):
            self.clients = [8]
            self.variants = {'ramsql': 'ramsql', 'ramsql-row': 'ramsql', 'ramsql-row-indexed': 'ramsql'}
            if case == 'indexed':
                self.variants.update({'postgres': 'postgres', 'irdb-reviewer': 'irdb',
                                      'postgres-indexed': 'postgres', 'irdb-indexed': 'irdb'})
        if self.paired:
            self.clients = [8]
            self.variants = {'ramsql': 'ramsql', 'ramsql-candidate': 'ramsql',
                             'irdb-reviewer': 'irdb', 'irdb-result-cache': 'irdb'}
            if case == 'paired-cache-proof':
                self.variants = {'ramsql-cached': 'ramsql', 'ramsql-candidate-cached': 'ramsql', 'irdb-result-cache': 'irdb'}
            if case == 'paired-repeated':
                self.variants.update({'ramsql-cached': 'ramsql', 'ramsql-candidate-cached': 'ramsql'})
            if case == 'paired-retail':
                self.variants['postgres'] = 'postgres'
                if candidate_only:
                    self.variants.pop('ramsql')
            self.candidate = RUNTIME / 'candidate-build/ramsql/bin/ramsql'
            provenance = json.loads((RUNTIME / 'candidate-build/ramsql-provenance.json').read_text())
            if digest(self.candidate) != provenance['binary_sha256']:
                raise ValueError('Candidate RamSQL binary changed')
            self.report['ramsql_candidate'] = provenance
        self.report.update(suite='irdb-sensitivity', case=case, policy=self.policy, cases=self.scenarios,
                           clients=self.clients,
                           sql='repeated classic statements' if case.endswith('repeated') else 'reviewer BI variable SQL',
                           reference=dict(version=VERSIONS['irdb']['version'], settings={name: SETTINGS.get(name, SETTINGS['irdb-reviewer'])
                                          for name, engine in self.variants.items() if engine == 'irdb'}))
        self.save()

    def irdb_settings(self):
        return self.report['reference']['settings'][self.variant]

    def irdb_database(self):
        if self.variant == 'irdb-indexed':
            return 'live_sales_subset_clustered'
        return super().irdb_database()

    def sql_folder(self, engine):
        return 'sql' if self.case.endswith('repeated') else super().sql_folder(engine)

    def prepare_trial(self, engine, variant, trial):
        if self.case not in ('indexed', 'ramsql-layout'):
            return
        label = f'{variant}-{trial}'
        if engine == 'postgres':
            self.sql(engine, label + '-reset-index', 'DROP INDEX IF EXISTS bi.sensitivity_sales_store')
        if variant in ('ramsql-row-indexed', 'postgres-indexed'):
            sales = 'bi.sales' if engine == 'postgres' else 'sales'
            self.sql(engine, label + '-create-index', f'CREATE INDEX sensitivity_sales_store ON {sales} (store_id)')

    def run(self):
        self.generate()
        reference_variant = next((name for name, engine in self.variants.items() if engine == 'irdb'), None)
        if reference_variant is not None:
            self.variant = reference_variant
            self.prepare_irdb()
        if self.case == 'indexed':
            self.prepare_irdb_indexes({'sales': self.rows['sales']}, columns={'sales': 'store_id'}, rewrite_config=False)
        for trial in range(1, self.policy['trials'] + 1):
            # The second trial mirrors the first engine order and the client order.
            order = list(self.variants) if trial == 1 else list(reversed(self.variants))
            self.clients.sort(reverse=trial != 1)
            for variant in order:
                if self.variants[variant] == 'irdb':
                    self.variant = variant
                if self.paired:
                    self.binary = self.candidate if variant.startswith('ramsql-candidate') else self.published
                try:
                    self.run_trial(self.variants[variant], trial, variant=variant)
                except (OSError, KeyError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
                    self.report['gaps'].append(f'{variant} trial {trial}: {error}')
                    self.save()

    def publish(self):
        rows = []
        for clients in sorted(self.clients):
            for variant, engine in self.variants.items():
                windows = [row for row in self.report['observations'] if row['clients'] == clients and row['variant'] == variant]
                verified = len(windows) == self.policy['trials'] and all(not row['issues'] for row in windows)
                row = dict(variant=variant, engine=engine, clients=clients, verified=verified, windows=windows)
                if verified:
                    for field in ('rate', 'p99_ms'):
                        row[field] = median(window[field] for window in windows)
                    row['query_p99_ms'] = {name: median(window['scenarios'][name]['p99_ms'] for window in windows)
                                           for name in self.scenarios}
                rows.append(row)
        complete = not self.report['gaps'] and all(row['verified'] for row in rows)
        result = {key: self.report[key] for key in ('case', 'cases', 'policy', 'dataset', 'sql', 'ci', 'ramsql', 'reference', 'gaps')}
        result.update(complete=complete, rows=rows,
                      ramsql_variant_arguments=self.report.get('ramsql_variant_arguments', {}))
        if self.paired:
            result['ramsql_candidate'] = self.report['ramsql_candidate']
        (self.out / 'sensitivity.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        heading = f'## IRDB sensitivity · {self.case}\n\n{result["dataset"]["sales"]:,} sales rows, {self.policy["trials"]} × {self.policy["seconds"]}s per condition.\n'
        lines = [heading, '| Clients | Engine configuration | Ops/s | p99 ms |', '| ---: | --- | ---: | ---: |']
        for row in rows:
            values = f'{row["rate"]:.2f} | {row["p99_ms"]:.2f}' if row['verified'] else 'Incomplete | —'
            lines.append(f'| {row["clients"]} | {row["variant"]} | {values} |')
        if self.report['gaps']:
            lines.extend(['', *[f'- {gap}' for gap in self.report['gaps']]])
        summary = '\n'.join(lines) + '\n'
        print(summary, flush=True)
        if path := os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(path, 'a', encoding='utf-8') as target:
                target.write(summary)
        return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workload', choices=WORKLOADS)
    parser.add_argument('--candidate-only', action='store_true',
                        help='Skip the historical RamSQL baseline when qualifying the full BI mix')
    arguments = parser.parse_args()
    if arguments.candidate_only and arguments.workload != 'paired-retail':
        parser.error('--candidate-only requires paired-retail')
    campaign = Sensitivity(arguments.workload, candidate_only=arguments.candidate_only)
    try:
        campaign.run()
    finally:
        complete = campaign.publish()
    if not complete:
        raise SystemExit('Incomplete comparisons. See sensitivity.json and individual trial reports.')


if __name__ == '__main__':
    main()

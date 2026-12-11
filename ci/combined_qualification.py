"""Require matching original and full BI qualification for one executable."""
import json
import math
import os
from pathlib import Path
import sys

from bootstrap import VERSIONS
from live_benchmark import cases


BI_CASES = frozenset((
    'q01_region_quarter', 'q02_category_pivot', 'q03_top_products',
    'q04_segment_country_discount', 'q05_above_avg_customers', 'q06_nested_in',
    'q07_churn_exists', 'q08_cross_join_grid', 'q09_store_month_stats',
    'q10_best_store', 'q11_rank_in_category', 'q12_yoy_category',
    'q13_monthly_active', 'q14_brand_weekend', 'q15_union_rollup',
    'q16_store_drilldown', 'p01_region_quarter_month', 'p11_rank_month',
    'p12_before_after',
))
VARIANTS = {'ramsql-candidate', 'postgres', 'irdb-reviewer', 'irdb-result-cache'}


def covers_original_cases(original):
    """Every original case scored exactly once, whichever partitions the suites ran in.

    Size scaling may be left to the daily run; the advantage decision then says so."""
    suites = ('size-scaling', 'sales-subset', 'sales-full')
    if original.get('size_scaling_included') is False:
        suites = suites[1:]
    expected = [(suite, f'{name}/{clients}') for suite in suites for name, clients in cases(suite)]
    scored = [(suite['suite'], row['case']) for suite in original['suites'] for row in suite['rows']]
    return len(scored) == len(set(scored)) and set(scored) == set(expected)


def decide(original, bi, source):
    if (not original['qualified'] or not original['merge_allowed'] or original['errors'] or
            original['minimum_ratio'] != 2.0 or original['max_p99_ratio'] != 1.1 or
            original['fetch_all_correctness_status'] != 'success' or not covers_original_cases(original)):
        raise ValueError('Original qualification did not pass its unchanged gate')
    executable = bi['ramsql_candidate']
    expected = (source['revision'], executable['binary_sha256'])
    if executable['source'] != source or {
            (suite['source_revision'], suite['binary_sha256']) for suite in original['suites']} != {expected}:
        raise ValueError('Original and BI qualification used different executable pins')
    if (bi['case'] != 'paired-retail' or not bi['complete'] or bi['gaps'] or
            len(bi['cases']) != len(BI_CASES) or set(bi['cases']) != BI_CASES or
            bi['policy'] != dict(trials=2, ramp=3, warmup=8, seconds=60, rows=2000000)):
        raise ValueError('Full reviewer BI evidence is incomplete')
    rows = {row['variant']: row for row in bi['rows']}
    if len(bi['rows']) != len(VARIANTS) or rows.keys() != VARIANTS:
        raise ValueError('Full BI engine configurations are incomplete')
    notes = []
    for variant, row in rows.items():
        windows = row['windows']
        own = variant == 'ramsql-candidate'
        if (own and not row['verified']) or row['clients'] != 8 or len(windows) != 2:
            raise ValueError('Missing verified BI windows')
        for window in windows:
            if ((own and window['issues']) or window['clients'] != 8 or
                    set(window['scenarios']) != BI_CASES or not math.isfinite(window['rate']) or window['rate'] <= 0):
                raise ValueError('Invalid BI window')
            if not own:
                notes.extend(f'{variant}: {issue}' for issue in window['issues'])
            for name, scenario in window['scenarios'].items():
                if scenario['errors'] or scenario['wrong'] or scenario['verified'] <= 0 or scenario['verified'] != scenario['completed']:
                    # Only RAMSQL's own answers can fail the gate; a reference's are noted (owner's rule).
                    if variant == 'ramsql-candidate':
                        raise ValueError('BI window contains incorrect or unverified queries')
                    notes.append(f"{variant} {name}: {scenario['errors']} errors, {scenario['wrong']} wrong")
    ramsql = min(window['rate'] for window in rows['ramsql-candidate']['windows'])
    irdb = max(window['rate'] for variant in ('irdb-reviewer', 'irdb-result-cache') for window in rows[variant]['windows'])
    return dict(qualified=ramsql > irdb, source_revision=expected[0], binary_sha256=expected[1],
                original_minimum_gate=original['minimum_ratio'], bi_cases=len(BI_CASES),
                ramsql_min_qps=ramsql, irdb_max_qps=irdb, bi_ratio=ramsql / irdb, reference_notes=notes)


def main():
    try:
        if os.environ['ORIGINAL_GATE'] != 'success' or os.environ['BI_RESULT'] != 'success':
            raise ValueError('An upstream qualification job failed')
        original, bi = (json.loads(Path(name).read_bytes()) for name in sys.argv[1:])
        result = decide(original, bi, VERSIONS['ramsql'])
    except (ValueError, KeyError, OSError, TypeError) as error:
        result = dict(qualified=False, error=str(error))
    report = json.dumps(result, indent=2) + '\n'
    Path('combined-qualification.json').write_text(report, encoding='utf-8')
    print(report, end='')
    return 0 if result['qualified'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

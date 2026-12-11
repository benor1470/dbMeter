"""Render all live results and fail closed before allowing a performance claim."""
import argparse
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import xml.etree.ElementTree as ET

from bootstrap import ROOT, QUERY_KINDS, SIZE_PARTITIONS, VERSIONS, source_read_cache_bytes
from live_benchmark import campaign_scope, cases, check_original_inputs, focused_lookup_case, read_cache_admission, irdb_index_tables, irdb_settings, PROFILES, ENGINES
from runner import validate_ci, actions_context, validate_same_run

SUITES = ('size-scaling', 'sales-subset', 'sales-full')
MIXED = {
    'sales-subset': {'s1_region', 's2_category', 's3_top_products', 's4_segment_discount', 's5_high_value_customers', 's6_store_category_mix'},
    'sales-full': {'q1_region_month', 'q2_category_rank', 'q3_top_products', 'q4_segment_discount_rollup', 'q5_high_value_customers', 'q6_store_category_mix'},
}
MIN_RATIO = 2.0
MAX_P99_RATIO = 1.10
CAPABILITY_CHECKS = {'cap_a_text_200_bytes', 'cap_b_9_columns', 'cap_c_20_more_tables'}



def canonical_lookup_attached(source, campaign):
    """A size-scaling campaign whose pin asks for the kernel pk path ran with the launcher's map, and in the pk
    campaign the kernel answered."""
    if source.get('canonical_lookup') is not True or campaign.get('suite') != 'size-scaling':
        return True
    sessions = campaign.get('canonical_lookup_sessions') or []
    startup = campaign.get('ramsql_server_arguments')
    answered = any(session.get('direct_replies', 0) > 0 for session in sessions)
    return bool(sessions) and isinstance(startup, list) and startup.count('--experimental-table-map-fd') == 1 and (
        campaign.get('query_kind') != 'pk' or answered)

def check_xml(path, expected):
    root = ET.parse(path).getroot()
    nodes = list(root.iter('testcase'))
    if {node.attrib['name'] for node in nodes} != expected or len(nodes) != len(expected):
        raise ValueError('Original correctness cases were dropped or duplicated')
    if any(list(node) for node in nodes):
        raise ValueError('Original correctness cases failed or were skipped')


def percentile(histograms, percentage):
    """Same log-linear bucket midpoint convention as dbMeter's Histogram."""
    bins = defaultdict(int)
    count = 0
    minimum, maximum = None, 0
    for histogram in histograms:
        if histogram['subBits'] != 5 or sum(histogram['buckets'].values()) != histogram['count']:
            raise ValueError('Invalid histogram')
        count += histogram['count']
        minimum = histogram['min'] if minimum is None else min(minimum, histogram['min'])
        maximum = max(maximum, histogram['max'])
        for key, value in histogram['buckets'].items():
            if int(key) < 0 or value < 0:
                raise ValueError('Negative histogram value')
            bins[int(key)] += value
    if not count:
        raise ValueError('Empty latency histogram')
    rank, seen = math.ceil(percentage * count / 100), 0
    for index, size in sorted(bins.items()):
        seen += size
        if seen >= rank:
            low = index if index < 32 else (index % 32 + 32) << (index // 32 - 1)
            high = index if index < 32 else ((index % 32 + 33) << (index // 32 - 1)) - 1
            return max(minimum, min(maximum, (low + high) // 2))
    raise ValueError('Histogram count mismatch')


def read_run(folder, campaign, run):
    if run['returncode'] != 0 or not run.get('report'):
        raise ValueError('JDBC command failed or produced no report')
    path = (folder / run['report']).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError('Report escapes artifact folder')
    raw = json.loads(path.read_text())
    scenario, clients = run['case'].split('/')
    clients = int(clients)
    if raw.get('dbmeterReport') != 1 or len(raw['nodes']) != 1:
        raise ValueError('Expected one unmerged original dbMeter node')
    if raw['database']['label'] != run['engine']:
        raise ValueError('Actual JDBC report engine label differs from scheduled engine')
    settings = raw['nodes'][0]['settings']
    policy = PROFILES[campaign['profile']]
    expected = dict(threads=clients, duration='PT1M' if policy['duration'] == '60s' else 'PT3S',
                    warmup='PT15S' if policy['warmup'] == '15s' else 'PT2S',
                    rampUp='PT5S' if policy['ramp'] == '5s' else 'PT1S')
    if settings != expected:
        raise ValueError('JDBC phases or client count differ from declared policy')
    seconds = (raw['measuredEnd'] - raw['measuredStart']) / 1000
    requested = 60 if campaign['profile'] == 'qualification' else 3
    if not math.isfinite(seconds) or seconds < requested - .001:
        raise ValueError('Incomplete measured window')
    expected_scenarios = MIXED[campaign['suite']] if scenario == 'mixed' else {scenario}
    if set(raw['scenarios']) != expected_scenarios:
        raise ValueError('Workload scenarios were dropped or substituted')
    values = list(raw['scenarios'].values())
    for name, value in raw['scenarios'].items():
        # RAMSQL's own SQL errors fail its trial; a reference's are returned and noted by summarize.
        if value['errors'] and run['engine'] == 'ramsql':
            raise ValueError(f'Measured SQL errors in {name}: {value["errors"]}')
        if value['count'] <= 0:
            raise ValueError('No successful execution of declared scenario ' + name)
        if value['latencyMicros']['count'] != value['count']:
            raise ValueError('Inconsistent latency histogram in ' + name)
    return dict(qps=sum(value['count'] for value in values) / seconds,
                errors={name: value['errors'] for name, value in raw['scenarios'].items() if value['errors']},
                p99_us=percentile([value['latencyMicros'] for value in values], 99),
                scenarios={name: dict(qps=value['count'] / seconds,
                                      p99_us=percentile([value['latencyMicros']], 99))
                           for name, value in raw['scenarios'].items()})


def verify_socket_redirection(campaign):
    pin = VERSIONS.get('socket_redirection')
    if pin is None:
        return None
    proof = campaign['socket_redirection']
    digest = proof['probe_sha256']
    if proof['source'] != pin or proof['mode'] != pin['mode'] or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Socket probe provenance differs from the configured transport')
    for family in ('AF_INET', 'AF_INET6'):
        control = proof['wire'][f'control/{family}']
        if (len(control) != 2 or not all(count > 0 for count in control)
                or proof['wire'][f'duplex/{family}'] != [0, 0]):
            raise ValueError('In-scope socket redirection evidence is incomplete')
    sessions = proof['sessions']
    groups = {session['cgroup'] for session in sessions}
    ports = {session['port'] for session in sessions}
    if (len(sessions) != 1 + campaign['policy']['trials'] or len(groups) != len(sessions) or
            len(ports) != 1 or not all(group.startswith('/dbmeter-loopback-') for group in groups)):
        raise ValueError('Socket redirection is unverified for a benchmark session')
    return digest


def summarize(folder, lookup_clients=None):
    campaign = json.loads((folder / 'campaign.json').read_text())
    suite = campaign['suite']
    if suite not in SUITES or campaign['profile'] not in PROFILES:
        raise ValueError('Unknown suite/profile')
    size_partition = campaign.get('size_partition')
    query_kind = campaign.get('query_kind')
    expected = {f'{name}/{clients}' for name, clients in cases(suite, size_partition, query_kind)}
    if lookup_clients is not None:
        if query_kind is not None:
            raise ValueError('A focused lookup cannot also be a query-kind partition')
        name, clients = focused_lookup_case(suite, campaign['profile'], size_partition, lookup_clients)
        if campaign.get('lookup_clients') != lookup_clients:
            raise ValueError('Focused lookup does not match the scheduled client count')
        expected = {f'{name}/{clients}'}
    if set(campaign['expected_cases']) != expected or campaign['policy'] != PROFILES[campaign['profile']]:
        raise ValueError('Declared benchmark matrix/policy changed')
    issues = list(campaign.get('gaps', []))
    # The reference engines' own errors and wrong answers are noted, never held against RAMSQL (owner's rule).
    notes = []
    if campaign.get('diagnostic_only'):
        issues.append('Selected-read diagnostics cannot qualify the all-case advantage gate')
    try:
        validate_ci(campaign.get('ci', {}), campaign['input_revision'])
    except (ValueError, TypeError, KeyError) as error:
        issues.append('CI provenance: ' + str(error))
    if campaign.get('error'):
        issues.append(campaign['error'])
    if campaign.get('completed') is not True:
        issues.append('Campaign did not complete')
    checks_passed = campaign.get('checks') or {}
    if checks_passed.get('ramsql') is not True:
        issues.append('Original RAMSQL correctness checks did not pass')
    for engine in ENGINES:
        if engine != 'ramsql' and checks_passed.get(engine) is not True:
            notes.append(f'{engine}: original correctness checks did not pass')
    reference = campaign.get('irdb_reference', {})
    if (not isinstance(reference, dict) or reference.get('pin') != VERSIONS['irdb']
            or reference.get('clustered_indexes') != irdb_index_tables(suite)
            or reference.get('settings') != irdb_settings().splitlines()
            or reference.get('database') != 'live_' + suite.replace('-', '_') + '_clustered'):
        issues.append('IRDB reference indexes/cache/vendor provenance missing or inconsistent')
    for engine in ENGINES:
        checks = ({f's{size}_{kind}' for size in (100, 512, 1000, 10000, 100000, 1000000) for kind in ('a_pk', 'b_filter', 'c_topn', 'd_last')}
                  if suite == 'size-scaling' else {'a_totals'} | MIXED[suite])
        if suite == 'size-scaling' and engine == 'postgres':
            checks |= CAPABILITY_CHECKS
        try:
            check_xml(folder / (engine + '-checks.xml'), checks)
        except (OSError, ValueError, KeyError, ET.ParseError) as error:
            (issues if engine == 'ramsql' else notes).append(engine + ' correctness evidence: ' + str(error))
    if suite == 'size-scaling' and campaign.get('ramsql_capability_probes_passed') is not True:
        issues.append('Original RAMSQL capability checks did not pass')
    if suite == 'size-scaling':
        try:
            check_xml(folder / 'ramsql-capabilities.xml', CAPABILITY_CHECKS)
        except (OSError, ValueError, KeyError, ET.ParseError) as error:
            issues.append('RAMSQL capability evidence: ' + str(error))
    try:
        check_original_inputs(campaign.get('original_input_sha256'))
    except ValueError as error:
        issues.append(str(error))
    source = VERSIONS['ramsql']
    if campaign['ramsql']['source'] != source:
        issues.append('RAMSQL source differs from pinned candidate')
    startup = campaign.get('ramsql_server_arguments', [])
    locality = source.get('reactor_cpu_locality') is True
    if not isinstance(startup, list) or startup.count('--reactor-cpu-locality') != int(locality):
        issues.append('RAMSQL receive-CPU locality arguments differ from the pin')
    idle = source.get('reactor_idle_priority') is True
    if not isinstance(startup, list) or startup.count('--reactor-idle-priority') != int(idle):
        issues.append('RAMSQL reactor idle-priority arguments differ from the pin')
    if not canonical_lookup_attached(source, campaign):
        issues.append('RAMSQL canonical pk lookup was pinned but not attached or never answered')
    manifest = source.get('dependency_manifest_sha256')
    if manifest and campaign['ramsql'].get('dependency_manifest_sha256') != manifest:
        issues.append('RAMSQL dependency manifest differs from the source pin')
    cache_request = source_read_cache_bytes(source)
    if cache_request:
        try:
            startup = campaign['ramsql_server_arguments']
            flag = '--read-cache-bytes'
            if not isinstance(startup, list):
                raise ValueError('RAMSQL startup cache arguments are missing')
            offset = startup.index(flag)
            if startup.count(flag) != 1 or startup[offset + 1] != str(cache_request):
                raise ValueError('RAMSQL startup cache request differs from its pin')
            admission = read_cache_admission(cache_request, campaign['ramsql_machine_capacity'])
            if admission != campaign['ramsql_read_cache']:
                raise ValueError('RAMSQL cache admission differs from the capacity probe')
        except (KeyError, IndexError, TypeError, ValueError) as error:
            issues.append('RAMSQL cache provenance: ' + str(error))
    release = source.get('release')
    if release and campaign['ramsql']['binary_sha256'] != release['image_sha256']:
        issues.append('RAMSQL binary differs from pinned published release')
    socket_probe_sha256 = None
    try:
        socket_probe_sha256 = verify_socket_redirection(campaign)
    except (ValueError, KeyError, TypeError) as error:
        issues.append('Socket redirection evidence: ' + str(error))
    correctness_issues = sorted(set(issues))
    grouped = defaultdict(list)
    seen = set()
    for run in campaign['runs']:
        key = (run['engine'], run['case'], run['trial'])
        if key in seen or run['engine'] not in ENGINES or run['case'] not in expected or not 1 <= run['trial'] <= campaign['policy']['trials']:
            issues.append('Unexpected/duplicate trial: ' + str(key))
            continue
        seen.add(key)
        try:
            trial = read_run(folder, campaign, run)
            grouped[(run['engine'], run['case'])].append(trial)
            for name, count in trial['errors'].items():
                notes.append(f'{key}: {count} SQL errors in {name}')
        except (KeyError, ValueError, OSError, TypeError) as error:
            issues.append(str(key) + ': ' + str(error))
    rows = []
    for case in sorted(expected):
        engines = {}
        for engine in ENGINES:
            trials = grouped[(engine, case)]
            if len(trials) != campaign['policy']['trials']:
                issues.append(f'{case}: missing valid {engine} trials')
                continue
            engines[engine] = dict(median_qps=statistics.median(t['qps'] for t in trials),
                                   min_qps=min(t['qps'] for t in trials), max_qps=max(t['qps'] for t in trials),
                                   median_p99_us=statistics.median(t['p99_us'] for t in trials))
        row = dict(case=case, engines=engines, advantage=False)
        if case.startswith('mixed/'):
            row['scenarios'] = {}
            for scenario in sorted(MIXED[suite]):
                row['scenarios'][scenario] = {}
                for engine in engines:
                    samples = [trial['scenarios'][scenario] for trial in grouped[(engine, case)]]
                    row['scenarios'][scenario][engine] = dict(
                        median_qps=statistics.median(sample['qps'] for sample in samples),
                        median_p99_us=statistics.median(sample['p99_us'] for sample in samples),
                    )
        if len(engines) == 3:
            ram = engines['ramsql']
            fastest = max(engines[e]['median_qps'] for e in ('postgres', 'irdb'))
            row['ratio_to_fastest'] = ram['median_qps'] / fastest
            row['advantage'] = (row['ratio_to_fastest'] >= MIN_RATIO
                                and ram['min_qps'] > max(engines[e]['max_qps'] for e in ('postgres', 'irdb'))
                                and all(ram['median_p99_us'] <= MAX_P99_RATIO * engines[e]['median_p99_us'] for e in ('postgres', 'irdb')))
        rows.append(row)
    thresholds_met = campaign['profile'] == 'qualification' and not issues and all(row['advantage'] for row in rows)
    qualifies = lookup_clients is None and thresholds_met
    return dict(schema=1, suite=suite, profile=campaign['profile'], qualified=qualifies, size_partition=size_partition,
                **({'query_kind': query_kind} if query_kind is not None else {}),
                source_revision=campaign['ramsql']['source']['revision'], binary_sha256=campaign['ramsql']['binary_sha256'],
                input_revision=campaign['input_revision'], ci=campaign.get('ci', {}), read_cache_bytes_requested=cache_request,
                socket_probe_sha256=socket_probe_sha256,
                correctness_evidence_passed=not correctness_issues, correctness_issues=correctness_issues,
                reused_references=campaign.get('reused_references', {}),
                issues=sorted(set(issues)), reference_notes=sorted(set(notes)), rows=rows,
                **({'lookup_threshold_met': thresholds_met} if lookup_clients is not None else {}))


def markdown(summary):
    scope = campaign_scope(summary['suite'], summary.get('size_partition'), summary.get('query_kind'))
    cache_request = summary.get('read_cache_bytes_requested', 0)
    status = ('**QUALIFIED significant advantage**' if summary['qualified']
              else '**NOT QUALIFIED — keep the PR unmerged; no README performance claim.**')
    if cache_request:
        outcome = 'passed' if summary['qualified'] else 'failed'
        status = f'Opt-in cache diagnostic ({cache_request:,} requested bytes). Formal advantage thresholds **{outcome}**.'
    lines = [f"## Live {scope} — {summary['profile']}", '',
             status, '',
             'All rates are queries/transactions per second at the original JDBC boundary. Bold ratios highlight at least 2× measured leads, including limited leads that do not pass the full gate.', '',
             '| Workload / clients | RAMSQL | PostgreSQL | IRDB | RAMSQL / fastest reference |',
             '| --- | ---: | ---: | ---: | ---: |']
    if 'correctness_evidence_passed' in summary:
        status = 'passed' if summary['correctness_evidence_passed'] else 'failed'
        lines[4:4] = [f'Original correctness and capacity evidence: **{status}**.', '']
    if summary.get('ci', {}).get('run_url'):
        lines[2:2] = [f"Evidence: {summary['ci']['run_url']}", '']
    for row in summary['rows']:
        cells = [row['case']]
        for engine in ENGINES:
            stats = row['engines'].get(engine)
            cells.append(f"{stats['median_qps']:,.2f}" if stats else 'not scored')
        ratio = row.get('ratio_to_fastest')
        cells.append(('**' if ratio >= MIN_RATIO else '') + f'{ratio:.2f}×' + ('**' if ratio >= MIN_RATIO else '') if ratio is not None else 'unqualified')
        lines.append('| ' + ' | '.join(cells) + ' |')
    lines += ['', 'Gate: all original checks, all declared cases, all three engines, three 60-second trials; at least 2× the faster reference in each case, separated trial ranges, and median p99 no more than 10% worse than either reference. Smoke results never qualify.', '']
    reused = summary.get('reused_references') or {}
    if reused:
        lines += ['Reused reference trials (their pins, settings, the frozen inputs, this harness and the runner type '
                  'are unchanged; their correctness checks ran again in this run). They come from another VM of the '
                  'same runner type:', '']
        names = dict(postgres='PostgreSQL', irdb='IRDB')
        lines += [f"- {names.get(e, e)}: {r['run_url']} (recorded {r['recorded']}, key {r['key'][:12]})"
                  for e, r in reused.items()] + ['']
    for row in summary['rows']:
        if not row.get('scenarios') or not row['engines']:
            continue
        lines += [f"### Query timings within {row['case']}", '',
                  '| Original scenario | RAMSQL q/s · p99 ms | PostgreSQL q/s · p99 ms | IRDB q/s · p99 ms |',
                  '| --- | ---: | ---: | ---: |']
        for name, engines in row['scenarios'].items():
            cells = [name]
            for engine in ENGINES:
                stats = engines.get(engine)
                cells.append(f"{stats['median_qps']:.2f} · {stats['median_p99_us'] / 1000:.2f}" if stats else 'unscored')
            lines.append('| ' + ' | '.join(cells) + ' |')
        lines.append('')
    if summary['issues']:
        lines += ['Gaps and invalid/missing evidence:', ''] + ['- ' + issue for issue in summary['issues']]
    if summary.get('reference_notes'):
        lines += ['', "Reference engines' own errors (noted; they do not fail RAMSQL's gate, and their timings still count):",
                  ''] + ['- ' + note for note in summary['reference_notes']]
    return '\n'.join(lines) + '\n'


def publish(text):
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as stream:
            stream.write(text)


def complete_partitions(suite, partitions):
    """One unpartitioned artifact, or disjoint partitions that together cover every size-scaling case once.

    A partition is a size, or a (size, query kind) pair; the two forms cannot be mixed."""
    if partitions == [None]:
        return True
    if suite != 'size-scaling' or len(set(partitions)) != len(partitions):
        return False
    by_size = set(SIZE_PARTITIONS)
    by_kind = {(size, kind) for size in SIZE_PARTITIONS for kind in QUERY_KINDS}
    return set(partitions) in (by_size, by_kind)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='verb', required=True)
    suite = sub.add_parser('suite')
    suite.add_argument('--suite', required=True, choices=SUITES)
    suite.add_argument('--size-partition', type=int, choices=SIZE_PARTITIONS)
    suite.add_argument('--lookup-clients', type=int, choices=(1, 8))
    suite.add_argument('--query-kind', choices=QUERY_KINDS)
    gate = sub.add_parser('gate')
    gate.add_argument('--root', type=Path, required=True)
    args = parser.parse_args()
    if args.verb == 'suite':
        folder = ROOT / 'reports/live' / campaign_scope(args.suite, args.size_partition, args.query_kind)
        folder.mkdir(parents=True, exist_ok=True)
        try:
            summary = summarize(folder, args.lookup_clients)
            if (summary['suite'] != args.suite or summary['size_partition'] != args.size_partition
                    or summary.get('query_kind') != args.query_kind):
                raise ValueError('Evidence differs from the scheduled benchmark partition')
        except (OSError, ValueError, KeyError, TypeError) as error:
            summary = dict(suite=args.suite, profile='unknown', qualified=False, size_partition=args.size_partition,
                           **({'query_kind': args.query_kind} if args.query_kind else {}), rows=[], issues=['Incomplete/unreadable evidence: ' + str(error)])
        passed = summary.get('correctness_evidence_passed') is True
        (folder / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        text = markdown(summary)
        if args.lookup_clients is not None:
            passed = passed and summary.get('lookup_threshold_met') is True
            outcome = 'met' if passed else 'missed'
            text = f'# Original {args.size_partition:,}-row lookup, {args.lookup_clients} clients, {outcome} the per-case thresholds\n\n' + text
        (folder / 'summary.md').write_text(text)
        publish(text)
        if not passed:
            raise SystemExit(1)
    else:
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        current_ci = actions_context(revision)
        summaries, errors = [], []
        fetch_all_result = os.environ.get('DBMETER_FETCH_ALL_RESULT')
        if fetch_all_result != 'success':
            errors.append('Original fetch-all correctness job did not pass: ' + str(fetch_all_result))
        folders = list(args.root.rglob('campaign.json'))
        suites_by_name = defaultdict(list)
        for path in folders:
            try:
                name = json.loads(path.read_text())['suite']
                if name not in SUITES:
                    raise ValueError('Unknown campaign suite')
                suites_by_name[name].append(path.parent)
            except (OSError, ValueError, KeyError, TypeError) as error:
                errors.append('Unreadable campaign artifact: ' + str(error))
        # Size scaling runs once a day; other runs gate on the remaining suites and say so.
        size_scaling = os.environ.get('DBMETER_SIZE_SCALING', 'true') == 'true'
        for name in SUITES:
            if name == 'size-scaling' and not size_scaling and not suites_by_name[name]:
                continue
            entries = []
            try:
                entries = [summarize(path) for path in suites_by_name[name]]
            except (ValueError, KeyError, OSError, TypeError) as error:
                errors.append(name + ': ' + str(error))
            partitions = [entry['size_partition'] if entry.get('query_kind') is None
                          else (entry['size_partition'], entry['query_kind']) for entry in entries]
            if not complete_partitions(name, partitions):
                errors.append(name + ': one full artifact or the complete disjoint size partitions are required')
            summaries.extend(entries)
        for key in ('source_revision', 'binary_sha256', 'input_revision', 'socket_probe_sha256'):
            if len({s[key] for s in summaries}) != 1:
                errors.append('Inconsistent candidate/input provenance: ' + key)
        for summary in summaries:
            try:
                validate_same_run(summary['ci'], current_ci)
            except ValueError as error:
                errors.append(str(error))
        passed = not errors and all(s['qualified'] for s in summaries)
        cache_request = source_read_cache_bytes(VERSIONS['ramsql'])
        result = dict(schema=1, qualified=passed, merge_allowed=passed and not cache_request,
                      fetch_all_correctness_status=fetch_all_result, size_scaling_included=size_scaling,
                      diagnostic_only=bool(cache_request), read_cache_bytes_requested=cache_request,
                      minimum_ratio=MIN_RATIO, max_p99_ratio=MAX_P99_RATIO,
                      workflow_run=f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}",
                      run_attempt=os.environ.get('GITHUB_RUN_ATTEMPT'), errors=errors, suites=summaries)
        (ROOT / 'reports').mkdir(exist_ok=True)
        (ROOT / 'reports/advantage.json').write_text(json.dumps(result, indent=2) + '\n')
        if cache_request:
            outcome = 'met' if passed else 'missed'
            text = f'# Pinned cache diagnostic {outcome} the formal advantage thresholds\n'
        else:
            text = ('# Proven significant RAMSQL advantage\n' if passed else '# Advantage gate failed — do not merge or claim a win\n')
        if not size_scaling:
            text += '\nSize scaling is not part of this run: it runs once a day (scheduled run of this workflow).\n'
        text += '\n' + '\n'.join(markdown(s) for s in summaries)
        text += '\n'.join('- ' + error for error in errors) + '\n'
        (ROOT / 'reports/advantage.md').write_text(text)
        publish(text)
        if not passed:
            raise SystemExit(1)


if __name__ == '__main__':
    main()

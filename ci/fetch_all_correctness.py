"""Consume each original fetch-all scenario and verify its complete row count.

Separate correctness evidence; never adds or removes a timed advantage case.
The server keeps the normal benchmark budgets. All clients use a 1 GiB heap
here to consume the full result; timed trials retain their existing 256 MiB.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

from bootstrap import ROOT, digest
from evidence import check_xml
from live_benchmark import Campaign, ENGINES, SIZES, original_inputs
from qualify_receive_cpu_loopback import LoopbackCampaign


def definitions(path):
    values = dict(line.split('=', 1) for line in path.read_text().splitlines()
                  if '=' in line and not line.lstrip().startswith('#'))
    return {f'fetch_all_s{size}': (values[f'scenario.s{size}_fetch_all.sql'], size)
            for size in SIZES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--socket-probe', type=Path)
    args = parser.parse_args()
    fixed = ('size-scaling', 'qualification', 1000000)
    campaign = LoopbackCampaign(args.socket_probe, *fixed) if args.socket_probe else Campaign(*fixed)
    tests = definitions(ROOT / 'examples/size-scaling/ramsql.properties')
    campaign.report.update(correctness_only=True, diagnostic_only=True,
                           scope='Original fetch-all result completeness; no throughput claim',
                           fetch_all_sql={name: sql for name, (sql, _) in tests.items()},
                           fetch_all_checks={})
    try:
        if campaign.command('generate-original', [sys.executable, '-I', str(campaign.folder / 'gen.py')]):
            raise RuntimeError('Original size-scaling generator failed')
        campaign.report['original_input_sha256'] = original_inputs()
        classes = campaign.work / 'fetch-all-classes'
        classes.mkdir()
        if campaign.command('compile-fetch-all-verifier', [
                'javac', '--release', '11', '-encoding', 'UTF-8', '-Xlint:all,-serial',
                '-cp', str(ROOT / 'build/dbmeter.jar'), '-d', str(classes),
                str(ROOT / 'ci/FetchAllCorrectness.java')]):
            raise RuntimeError('Full-result JDBC verifier compilation failed')
        campaign.report['fetch_all_verifier'] = {
            'source': 'ci/FetchAllCorrectness.java',
            'sha256': digest(ROOT / 'ci/FetchAllCorrectness.java'),
            'scope': 'All original generated values, unique IDs and complete counts; unchanged Db/Config/JUnit',
            'reason': 'Original CheckRunner caps comparisons at 100000 rows',
        }
        campaign.setup()
        for engine in ENGINES:
            try:
                with campaign.running(engine):
                    if engine == 'ramsql':
                        for source in campaign.data_files:
                            campaign.psql(source)
                    report = campaign.out / (engine + '-fetch-all.xml')
                    command = ['java', '-Xms32m', '-Xmx1024m', '-cp',
                               os.pathsep.join(map(str, (classes, ROOT / 'build/dbmeter.jar'))),
                               'dbmeter.FetchAllCorrectness', str(campaign.configs[engine]),
                               str(report), str(campaign.out / (engine + '-fetch-all-values.json'))]
                    code = campaign.command(engine + '-fetch-all', command)
                    nodes = list(ET.parse(report).iter('testcase'))
                    campaign.report['fetch_all_checks'][engine] = dict(
                        returncode=code, passed=False,
                        cases={node.attrib['name']: not list(node) for node in nodes})
                    check_xml(report, set(tests))
                    if code:
                        raise RuntimeError('Original fetch-all JDBC command failed')
                    campaign.report['fetch_all_checks'][engine]['passed'] = True
            except (OSError, ValueError, RuntimeError, ET.ParseError, subprocess.SubprocessError) as error:
                campaign.report['fetch_all_checks'].setdefault(engine, {})['error'] = str(error)
            campaign.save()
        passed = (campaign.report.get('checks') == dict.fromkeys(ENGINES, True)
                  and campaign.report.get('ramsql_capability_probes_passed') is True
                  and all(campaign.report['fetch_all_checks'].get(engine, {}).get('passed') is True
                          for engine in ENGINES))
        campaign.report.update(completed=True, fetch_all_passed=passed)
        if not passed:
            raise RuntimeError('Original fetch-all requirements did not pass on every engine')
    finally:
        campaign.save()
        print(json.dumps(campaign.report.get('fetch_all_checks', {}), indent=2))


if __name__ == '__main__':
    main()

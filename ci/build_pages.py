"""Assemble the GitHub Pages results site: site/ plus the latest cache-proof summaries.

Usage: python ci/build_pages.py OUT [RESULTS_REF]
RESULTS_REF (default origin/benchmark-results) must be fetched; each suite's
cacheproof/latest/<suite>.json is copied to OUT/data, with data/index.json
naming the suites, the results commit and the publication time.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
SUITES = ('mix', 'scale', 'concurrency', 'skew', 'writes')


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8').stdout


def build(out, ref='origin/benchmark-results'):
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / 'site', out)
    (out / 'data').mkdir()
    commit = git('rev-parse', ref).strip()
    present = set(git('ls-tree', '--name-only', f'{commit}:cacheproof/latest').split())
    suites = []
    for suite in SUITES:
        if f'{suite}.json' not in present:
            continue
        summary = json.loads(git('show', f'{commit}:cacheproof/latest/{suite}.json'))
        (out / 'data' / f'{suite}.json').write_text(json.dumps(summary, separators=(',', ':')), encoding='utf-8')
        suites.append(suite)
    if not suites:
        raise SystemExit(f'no cache-proof summaries under {ref}:cacheproof/latest')
    index = dict(suites=suites, results_commit=commit, published=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()))
    (out / 'data' / 'index.json').write_text(json.dumps(index, indent=2) + '\n', encoding='utf-8')
    (out / '.nojekyll').write_text('', encoding='utf-8')
    return index


if __name__ == '__main__':
    print(json.dumps(build(sys.argv[1], *sys.argv[2:3])))

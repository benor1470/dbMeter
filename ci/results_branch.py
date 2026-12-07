"""Benchmark results kept in git, on the `benchmark-results` branch of this repository.

    python ci/results_branch.py checkout DIR            worktree of the branch (created empty if it does not exist)
    python ci/results_branch.py record ARTIFACTS DIR    copy one run's decisions and summaries to DIR/runs/<date>-<run>/
    python ci/results_branch.py publish DIR MESSAGE     commit DIR and push, rebasing on concurrent pushes

Layout of the branch:
    runs/<YYYY-MM-DD>-<run id>/   the gate decisions and summaries of one workflow run, plus manifest.json
    history.csv                   one line per recorded run
    cacheproof/<engine>/<key>.json   per-engine cache-proof results, reused while the key does not change
    cacheproof/latest.{json,md}   the latest cache-proof comparison
Only small summary files are kept; raw reports stay in the Actions artifacts.
"""
import csv
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

BRANCH = 'benchmark-results'
KEEP = ('advantage.json', 'advantage.md', 'combined-qualification.json', 'summary.json', 'summary.md',
        'sensitivity.json', 'sensitivity.md')
MAX_BYTES = 2 * 2**20
HISTORY = ('date', 'run', 'attempt', 'event', 'ref', 'commit', 'ramsql_revision', 'original_gate',
           'combined', 'cacheproof_valid', 'cacheproof_8_ramsql', 'cacheproof_8_postgres', 'cacheproof_8_irdb', 'cacheproof_8_irdb_nocache', 'cacheproof_suites', 'url')


def git(*args, cwd=None, check=True):
    done = subprocess.run(['git', *args], cwd=cwd, text=True, capture_output=True)
    if check and done.returncode:
        raise SystemExit(f"git {' '.join(args)} failed ({done.returncode}):\n{done.stdout}{done.stderr}")
    return done


def checkout(directory):
    directory = Path(directory)
    if directory.exists():
        return
    if git('fetch', '--depth=1', 'origin', f'+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}', check=False).returncode == 0:
        git('worktree', 'add', '--detach', str(directory), f'origin/{BRANCH}')
    else:
        git('worktree', 'add', '--detach', str(directory))
        git('checkout', '--orphan', BRANCH, cwd=directory)
        git('rm', '-rfq', '--ignore-unmatch', '.', cwd=directory)
        git('clean', '-fdxq', cwd=directory)
        (directory / 'README.md').write_text(__doc__)


def publish(directory, message):
    directory = Path(directory)
    if not (directory / '.git').exists():
        print(f'{directory} is not a checkout of {BRANCH}; nothing to publish')
        return
    git('config', 'user.name', 'github-actions[bot]', cwd=directory)
    git('config', 'user.email', '41898282+github-actions[bot]@users.noreply.github.com', cwd=directory)
    rebuild_history(directory)
    git('add', '-A', cwd=directory)
    # This job's own files: written or removed. Every job writes only files of its own run, suite or key, so
    # after another job's push they are written again on top of the new tip; history.csv is rebuilt.
    changes = {}
    for entry in git('status', '--porcelain', '-z', '--no-renames', cwd=directory).stdout.split('\0'):
        if entry and entry[3:] != 'history.csv':
            path = entry[3:]
            changes[path] = None if entry[0] == 'D' else (directory / path).read_bytes()
    if not changes:
        print('nothing new to record')
        return
    git('commit', '-qm', message, cwd=directory)
    for attempt in range(8):
        pushed = git('push', 'origin', f'HEAD:refs/heads/{BRANCH}', cwd=directory, check=False)
        if pushed.returncode == 0:
            print(f'recorded on {BRANCH}: {message}')
            return
        print(f'push rejected ({pushed.stderr.strip().splitlines()[-1:]}); writing this job\'s files on the new tip')
        time.sleep(2 ** attempt)
        git('fetch', '--depth=1', 'origin', f'+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}', cwd=directory)
        git('reset', '-q', '--hard', f'origin/{BRANCH}', cwd=directory)
        for path, content in changes.items():
            target = directory / path
            if content is None:
                target.unlink(missing_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        rebuild_history(directory)
        git('add', '-A', cwd=directory)
        git('commit', '-qm', message, cwd=directory, check=False)   # nothing to commit if another job wrote the same
    raise SystemExit(f'could not push to {BRANCH}')


def read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None


def record(artifacts, directory):
    """Copy the small decision and summary files of every downloaded artifact; append history.csv."""
    artifacts, directory = Path(artifacts), Path(directory)
    run_id = os.environ.get('GITHUB_RUN_ID', 'local')
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    target = directory / 'runs' / f'{today}-{run_id}'
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for path in sorted(artifacts.rglob('*')):
        if path.is_file() and path.name in KEEP and path.stat().st_size <= MAX_BYTES:
            relative = path.relative_to(artifacts)
            (target / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, target / relative)
            copied.append(str(relative))
    versions = json.loads((Path(__file__).resolve().parent / 'versions.json').read_text())
    url = f"{os.environ.get('GITHUB_SERVER_URL', '')}/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{run_id}"
    manifest = dict(run=run_id, attempt=os.environ.get('GITHUB_RUN_ATTEMPT'), event=os.environ.get('GITHUB_EVENT_NAME'),
                    ref=os.environ.get('GITHUB_REF_NAME'), commit=os.environ.get('GITHUB_SHA'), url=url,
                    ramsql=versions['ramsql'], files=copied)
    (target / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')

    advantage = next((read_json(p) for p in target.rglob('advantage.json')), None)
    combined = next((read_json(p) for p in target.rglob('combined-qualification.json')), None)
    suites = {p.parts[-2].removeprefix('cacheproof-'): read_json(p) for p in target.rglob('summary.json')
              if p.parts[-2].startswith('cacheproof-')}
    cacheproof = suites.get('mix', suites.get('evidence'))
    eight = {}
    for row in (cacheproof or {}).get('rows', []):
        if row['clients'] == 8:
            eight = {engine: round(stats['median_qps'], 2) for engine, stats in row['engines'].items()}
    flag = lambda doc, key: '' if doc is None else str(doc.get(key))
    manifest['history'] = dict(zip(HISTORY, [
        today, run_id, manifest['attempt'], manifest['event'], manifest['ref'], manifest['commit'],
        versions['ramsql'].get('revision'), flag(advantage, 'qualified'), flag(combined, 'qualified'),
        flag(cacheproof, 'valid'), eight.get('ramsql', ''), eight.get('postgres', ''), eight.get('irdb', ''), eight.get('irdb-nocache', ''),
        ' '.join(f"{name}:{(doc or {}).get('valid')}" for name, doc in sorted(suites.items())), url]))
    (target / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'recorded {len(copied)} file(s) in {target.relative_to(directory)}')


def rebuild_history(directory):
    """history.csv is derived from the run manifests, so concurrent runs never conflict over it."""
    rows = [m['history'] for m in map(read_json, sorted(Path(directory).glob('runs/*/manifest.json')))
            if m and 'history' in m]
    rows.sort(key=lambda r: (r['date'], str(r['run'])))
    with (Path(directory) / 'history.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, HISTORY, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    verb = sys.argv[1]
    if verb == 'checkout':
        checkout(sys.argv[2])
    elif verb == 'record':
        record(sys.argv[2], sys.argv[3])
    elif verb == 'publish':
        publish(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()

"""Serve the local dbMeter dashboard and dispatch its GitHub Actions workflows."""
from argparse import ArgumentParser
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
import time
from urllib.parse import urlsplit
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ci'))
from production_benchmark import CLIENTS, POLICIES, WORKLOADS, clients_from

REPO = 'benor1470/dbMeter'
WORKFLOW = 'ramsql-live-benchmarks.yml'
PREFIX = 'Production benchmark '
STATIC = Path(__file__).with_name('web')
CACHE = ROOT / 'reports/dashboard'
LOCAL = ROOT / 'reports/local'
LOCAL_ID = '[a-f0-9]{12}'
LOCAL_LOCK = threading.Lock()
RESULTS_BRANCH = 'benchmark-results'
CACHEPROOF_SUITES = ('mix', 'scale', 'concurrency', 'skew', 'writes')
CACHEPROOF_TTL = 300
CACHEPROOF_CACHE = dict(at=0.0, data=None)


def gh(*args):
    command = subprocess.run(['gh', *args, '-R', REPO], capture_output=True, text=True, timeout=60)
    if command.returncode:
        raise RuntimeError(command.stderr.strip() or 'GitHub CLI request failed')
    return command.stdout


def read_result(run_id, attempt):
    directory = CACHE / f'{run_id}.{attempt}'
    ready = directory / 'result.json'
    if ready.is_file():
        return json.loads(ready.read_text(encoding='utf-8'))
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as scratch:
        target = Path(scratch)
        gh('run', 'download', run_id, '-n', 'production-benchmark', '-D', scratch)
        files = list(target.glob('*/dashboard.json'))
        if len(files) != 1:
            raise RuntimeError('Expected one production benchmark report in the CI artifact')
        result = json.loads(files[0].read_text(encoding='utf-8'))
        if result['schema'] != 1 or str(result['ci']['run_id']) != run_id or str(result['ci']['run_attempt']) != str(attempt):
            raise RuntimeError('The report belongs to a different CI run or attempt')
        files[0].replace(ready)
    return result


def cacheproof_latest():
    """The latest stored comparison of each cache-proof suite, read from the results branch."""
    if CACHEPROOF_CACHE['data'] is not None and time.monotonic() - CACHEPROOF_CACHE['at'] < CACHEPROOF_TTL:
        return CACHEPROOF_CACHE['data']
    suites = []
    for suite in CACHEPROOF_SUITES:
        # `gh api` takes no -R, so this cannot go through gh().
        command = subprocess.run(['gh', 'api', '-H', 'Accept: application/vnd.github.raw+json',
                                  f'repos/{REPO}/contents/cacheproof/latest/{suite}.json?ref={RESULTS_BRANCH}'],
                                 capture_output=True, text=True, encoding='utf-8', timeout=60)
        if command.returncode:
            if 'Not Found' in command.stdout + command.stderr:
                continue   # this suite has not been measured yet
            raise RuntimeError(command.stderr.strip() or 'GitHub CLI request failed')
        suites.append(json.loads(command.stdout))
    CACHEPROOF_CACHE.update(at=time.monotonic(), data=suites)
    return suites


def run_history():
    fields = 'databaseId,displayTitle,status,conclusion,createdAt,url,headBranch'
    runs = json.loads(gh('run', 'list', '-w', WORKFLOW, '-e', 'workflow_dispatch', '-L', '35', '--json', fields))
    return [run for run in runs if run['displayTitle'].startswith(PREFIX)]


def historical_rows():
    with (ROOT / 'results/all_runs.csv').open(encoding='utf-8', newline='') as stream:
        records = list(csv.DictReader(stream))
    fields = ('engine', 'users', 'started_utc', 'variant', 'scenario', 'qps', 'p99_ms', 'wrong', 'errors')
    selected = [row for row in records if row['suite'] == 'bi' and row['scenario'] and row['started_utc']]
    selected.sort(key=lambda row: row['started_utc'], reverse=True)
    return [{key: row[key] for key in fields} for row in selected[:500]]


def local_status(folder, details=False):
    path = folder / 'status.json'
    state = json.loads(path.read_text(encoding='utf-8'))
    if state['status'] in ('queued', 'running') and (folder / 'stop').is_file():
        state.update(status='stopping', stage='Stopping the local benchmark…')
    if details:
        if log := state.get('log'):
            target = (folder / log).resolve()
            if target.is_relative_to(folder.resolve()) and target.is_file():
                with target.open('rb') as stream:
                    stream.seek(max(0, target.stat().st_size - 4096))
                    state['tail'] = stream.read().decode('utf-8', errors='replace')
        result = folder / 'results/dashboard.json'
        if state['status'] in ('success', 'incomplete', 'cancelled', 'failed') and result.is_file():
            state['result'] = json.loads(result.read_text(encoding='utf-8'))
    return state


def local_history():
    runs = [local_status(path) for path in LOCAL.glob('*') if re.fullmatch(LOCAL_ID, path.name) and
            (path / 'status.json').is_file()]
    return sorted(runs, key=lambda state: state['started'], reverse=True)[:35]


class LocalRunner:
    def __init__(self, args):
        self.args = args

    def launch(self, plan):
        if sys.platform not in ('linux', 'win32'):
            raise ValueError('Local benchmarks require x86-64 Linux or WSL2.')
        with LOCAL_LOCK:
            if any(run['status'] in ('queued', 'running', 'stopping') for run in local_history()):
                raise ValueError('A local benchmark is already running.')
            run_id = uuid4().hex[:12]
            folder = LOCAL / run_id
            folder.mkdir(parents=True)
            worker = ['dashboard/local_worker.py', run_id, plan['workload'], plan['profile'],
                      ','.join(map(str, plan['clients']))]
            try:
                revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True,
                                                   stderr=subprocess.DEVNULL, timeout=10).strip()
                worker += ['--revision', revision]
                if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, timeout=10).strip():
                    worker.append('--dirty')
            except (OSError, subprocess.SubprocessError):
                pass
            env = None
            if plan['irdb']:
                worker.append('--irdb')
            driver = self.args.irdb_driver
            if sys.platform == 'win32':
                wsl = ['wsl.exe'] + (['--distribution', self.args.wsl_distribution] if self.args.wsl_distribution else [])
                if driver and plan['irdb']:
                    driver = subprocess.check_output([*wsl, '--exec', 'wslpath', '-u', str(driver.resolve())],
                                                     text=True, timeout=15).strip()
                extra_path = ':'.join(self.args.tool_dir)
                command = [*wsl, '--cd', str(ROOT), '--exec', 'bash', '-lc',
                           'extra=$1; shift; if [ -n "$extra" ]; then export PATH="$extra:$PATH"; fi; exec python3 "$@"',
                           'dbmeter', extra_path, *worker]
            else:
                if self.args.tool_dir:
                    env = dict(os.environ, PATH=os.pathsep.join([*self.args.tool_dir, os.environ.get('PATH', '')]))
                command = [sys.executable, *worker]
            if driver and plan['irdb']:
                command += ['--irdb-driver', str(driver)]
            status = dict(plan, id=run_id, status='queued', stage='Launching the local runner', started=time.time(),
                          finished_windows=0, log='launcher.log')
            (folder / 'status.json').write_text(json.dumps(status), encoding='utf-8')
            try:
                with (folder / 'launcher.log').open('wb') as log:
                    process = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=log,
                                               stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
                                               start_new_session=sys.platform == 'linux')
            except OSError as error:
                self.fail(folder, status, str(error))
                raise
            threading.Thread(target=self.watch, args=(folder, process), daemon=True).start()
        return status

    @staticmethod
    def fail(folder, state, error):
        state.update(status='failed', stage=error, log='launcher.log')
        temp = folder / 'launcher-status.tmp'
        temp.write_text(json.dumps(state), encoding='utf-8')
        temp.replace(folder / 'status.json')

    @classmethod
    def watch(cls, folder, process):
        code = process.wait()
        state = local_status(folder)
        if state['status'] in ('queued', 'running', 'stopping'):
            cls.fail(folder, state, f'Local runner exited with code {code}. Review its startup log.')


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, ref, local, **kwargs):
        self.ref = ref
        self.local = local
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def send_json(self, value, status=200):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
            self.send_error(403)
            return
        if not path.startswith('/api/'):
            if path not in ('/', '/index.html', '/styles.css', '/app.js', '/published.json'):
                self.send_error(404)
                return
            super().do_GET()
            return
        try:
            if path == '/api/settings':
                self.send_json(dict(workloads=WORKLOADS, profiles=POLICIES, clients=CLIENTS, ref=self.ref,
                                    local=sys.platform in ('linux', 'win32')))
            elif path == '/api/runs':
                self.send_json(run_history())
            elif path == '/api/cacheproof':
                self.send_json(cacheproof_latest())
            elif path == '/api/history':
                self.send_json(historical_rows())
            elif path == '/api/local':
                self.send_json(local_history())
            elif match := re.fullmatch(r'/api/local/(' + LOCAL_ID + ')', path):
                folder = LOCAL / match[1]
                if (folder / 'status.json').is_file():
                    self.send_json(local_status(folder, details=True))
                else:
                    self.send_json(dict(error='Local run not found'), 404)
            elif match := re.fullmatch(r'/api/runs/([1-9][0-9]{0,17})', path):
                run_id = match[1]
                view = json.loads(gh('run', 'view', run_id, '--json',
                                     'status,conclusion,url,attempt,displayTitle,jobs'))
                if not view['displayTitle'].startswith(PREFIX):
                    self.send_json(dict(error='This run does not belong to the production benchmark workflow.'), 404)
                    return
                if view['status'] == 'completed':
                    try:
                        view['result'] = read_result(run_id, view['attempt'])
                    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
                        view['artifact_error'] = str(error)
                self.send_json(view)
            else:
                self.send_json(dict(error='Unknown endpoint'), 404)
        except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
            self.send_json(dict(error=str(error)), 502)

    def do_POST(self):
        host = f'127.0.0.1:{self.server.server_port}'
        if (self.headers.get('Host') != host or
                self.headers.get('Origin') != f'http://{host}' or
                self.headers.get('X-DbMeter-Request') != 'benchmark'):
            self.send_json(dict(error='Open the dashboard at its local address to start a run.'), 403)
            return
        try:
            if match := re.fullmatch(r'/api/local/(' + LOCAL_ID + ')/stop', self.path):
                folder = LOCAL / match[1]
                if (folder / 'status.json').is_file():
                    (folder / 'stop').touch()
                    self.send_json(dict(stopping=True), 202)
                else:
                    self.send_json(dict(error='Local run not found'), 404)
                return
            if self.path not in ('/api/runs', '/api/local'):
                self.send_json(dict(error='Unknown endpoint'), 404)
                return
            length = int(self.headers.get('Content-Length', '0'))
            if not 1 <= length <= 2048:
                raise ValueError('Invalid request size')
            body = json.loads(self.rfile.read(length))
            workload, profile = body['workload'], body['profile']
            if workload not in WORKLOADS or profile not in POLICIES:
                raise ValueError('Unknown benchmark profile')
            clients = clients_from(body['clients'])
            if self.path == '/api/local':
                if type(body.get('irdb')) is not bool:
                    raise ValueError('Choose whether to include IRDB')
                self.send_json(self.local.launch(dict(workload=workload, profile=profile, clients=clients,
                                                       irdb=body['irdb'])), 202)
                return
            token = uuid4().hex[:12]
            gh('workflow', 'run', WORKFLOW, '--ref', self.ref, '-f', f'production_workload={workload}',
               '-f', f'production_profile={profile}', '-f', 'production_clients=' + ','.join(map(str, clients)),
               '-f', f'request_id={token}')
            self.send_json(dict(request_id=token, actions_url=f'https://github.com/{REPO}/actions/workflows/{WORKFLOW}'), 202)
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            self.send_json(dict(error=str(error)), 400)
        except (OSError, RuntimeError, subprocess.SubprocessError) as error:
            self.send_json(dict(error=str(error)), 502)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8077)
    parser.add_argument('--ref', default='main', help='GitHub branch containing the benchmark workflow')
    parser.add_argument('--wsl-distribution', help='WSL distro for local runs on Windows')
    parser.add_argument('--tool-dir', action='append', default=[], help='Additional Linux executable directory for local runs')
    parser.add_argument('--irdb-driver', type=Path, help='Path to the pinned vendor JDBC jar for local runs')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/-]{0,199}', args.ref):
        parser.error('Invalid branch or tag')
    with ThreadingHTTPServer(('127.0.0.1', args.port), partial(Handler, ref=args.ref, local=LocalRunner(args))) as server:
        print(f'dbMeter dashboard at http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()


if __name__ == '__main__':
    main()

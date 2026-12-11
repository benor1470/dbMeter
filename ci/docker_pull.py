#!/usr/bin/env python3
"""Pull a pinned image without depending on Docker Hub's token service.

On a Linux runner the Docker daemon first gets Google's public Docker Hub mirror (mirror.gcr.io; no sign-in) as its
registry mirror, so docker.io pulls are served from there and fall back to Docker Hub only on a miss. Failures are
retried with backoff. The images are pinned by digest, so the mirror and every retry can only yield the same bytes.

    python3 ci/docker_pull.py IMAGE
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MIRROR = 'https://mirror.gcr.io'
DAEMON = Path('/etc/docker/daemon.json')


def use_mirror(log=sys.stderr):
    """Idempotent: add the mirror to the daemon's registry-mirrors and restart Docker (Linux, passwordless sudo)."""
    if not sys.platform.startswith('linux') or os.environ.get('DBMETER_DOCKER_MIRROR') == 'off':
        return False
    try:
        config = json.loads(DAEMON.read_text()) if DAEMON.exists() else {}
    except (OSError, ValueError):
        return False
    if MIRROR in config.get('registry-mirrors', []):
        return True
    config['registry-mirrors'] = [MIRROR] + list(config.get('registry-mirrors', []))
    written = subprocess.run(['sudo', '-n', 'tee', str(DAEMON)], input=json.dumps(config, indent=2), text=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    restarted = written.returncode == 0 and subprocess.run(['sudo', '-n', 'systemctl', 'restart', 'docker'],
                                                           capture_output=True).returncode == 0
    for _ in range(60):
        if restarted and subprocess.run(['docker', 'info'], capture_output=True).returncode == 0:
            print(f'docker: registry mirror {MIRROR}', file=log, flush=True)
            return True
        time.sleep(1)
    print('docker: could not enable the registry mirror; pulling from Docker Hub', file=log, flush=True)
    return False

DELAYS = (15, 30, 60, 120, 240)


def pull(image, log=sys.stderr):
    """Returns the last attempt's CompletedProcess (returncode 0 once a pull succeeded)."""
    use_mirror(log)
    for attempt, delay in enumerate((0,) + DELAYS):
        if delay:
            print(f'docker pull {image}: retry {attempt} in {delay}s', file=log, flush=True)
            time.sleep(delay)
        try:
            result = subprocess.run(['docker', 'pull', image], capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired as error:
            result = subprocess.CompletedProcess(error.cmd, 124, '', f'timed out after {error.timeout}s')
        if result.returncode == 0:
            return result
        print(result.stderr.strip(), file=log, flush=True)
    return result


if __name__ == '__main__':
    done = pull(sys.argv[1])
    print(done.stdout, end='')
    sys.exit(done.returncode)

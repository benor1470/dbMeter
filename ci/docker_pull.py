#!/usr/bin/env python3
"""Pull a pinned image, retrying Docker Hub's transient failures (auth or registry timeouts).

The images are pinned by digest, so a retry can only fetch the same bytes.

    python3 ci/docker_pull.py IMAGE
"""
import subprocess
import sys
import time

DELAYS = (15, 30, 60, 120, 240)


def pull(image, log=sys.stderr):
    """Returns the last attempt's CompletedProcess (returncode 0 once a pull succeeded)."""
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

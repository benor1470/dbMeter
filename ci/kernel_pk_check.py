#!/usr/bin/env python3
"""Correctness of RAMSQL's in-kernel pk path (diagnostic; needs sudo).

Starts RAMSQL with the size-scaling campaign's arguments inside the launcher's attachment, loads s<SIZE>, and runs
ci/KernelPkCheck.java: point reads (present and absent keys), reads right after another session's commits, and reads
while a writer keeps committing. Passes only when every answer is right AND the kernel answered most phase-1 reads.

    python3 ci/kernel_pk_check.py --binary BIN --launcher pg-local-launcher [--size 100000] [--lookups 200000]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ci'))
import local_gates as lg                      # noqa: E402
from canonical_lookup import attachment       # noqa: E402

CAPACITY = ('--workers', '--max-clients', '--table-rows', '--table-versions', '--work-rows', '--result-rows',
            '--experimental-table-map-row-bytes')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--binary', type=Path, required=True)
    ap.add_argument('--launcher', type=Path, required=True)
    ap.add_argument('--size', type=int, default=100000)
    ap.add_argument('--lookups', type=int, default=200000)
    ap.add_argument('--extra', default='', help='extra RAMSQL flags')
    args = ap.parse_args()
    work = Path(tempfile.mkdtemp(prefix='kernel-pk-check-'))
    port = lg.free_port()
    server_args = lg.size_scaling_args(port, len(os.sched_getaffinity(0))) + args.extra.split()
    capacity = [v for flag in CAPACITY if flag in server_args
                for v in server_args[server_args.index(flag):server_args.index(flag) + 2]]
    planned = json.loads(subprocess.check_output([str(args.binary), '--capabilities', *capacity], text=True, timeout=30))
    jar = next((ROOT / 'drivers').glob('postgresql-*.jar'))
    with attachment(args.launcher, port, planned['experimental_table_map_bytes'], work / 'kernel.log', pinned=False) as (fds, observed):
        arena, flows = fds
        argv = [str(args.binary), *server_args, '--experimental-table-map-fd', str(arena), '--experimental-flow-map-fd', str(flows)]
        server = subprocess.Popen(argv, stdout=open(work / 'ramsql.log', 'a'), stderr=subprocess.STDOUT, pass_fds=fds)
        try:
            lg.wait_port(port, server)
            seed = work / 'seed.sql'
            lg.fresh_seed(ROOT / 'build/size-scaling' / f'ramsql_load_t_{args.size}.sql', seed)
            with open(seed, 'rb') as data:
                subprocess.run(['psql', '-h', '127.0.0.1', '-p', str(port), '-U', 'postgres', '-d', 'ramsql', '-q',
                                '-v', 'ON_ERROR_STOP=1'], stdin=data, check=True, stdout=subprocess.DEVNULL)
            check = subprocess.run([lg.java(), '-cp', str(jar), str(ROOT / 'ci/KernelPkCheck.java'), str(port),
                                    str(args.size), str(args.lookups)], text=True, capture_output=True, timeout=900)
        finally:
            server.terminate()
            server.wait(30)
    print(check.stdout + check.stderr, end='')
    direct = observed.get('direct_replies', 0)
    lookups = int(next((part.split('=')[1] for part in check.stdout.split() if part.startswith('lookups=')), '0'))
    print(f'kernel replies {direct} of {lookups} lookups')
    if check.returncode != 0:
        sys.exit('kernel pk check: wrong answers')
    # Phase 1 (no writes) is where the kernel answers; phases 2 and 3 retire its plans on every commit.
    if direct < args.lookups * 8 // 10:
        sys.exit('kernel pk check: the kernel answered too few lookups to test it')


if __name__ == '__main__':
    main()

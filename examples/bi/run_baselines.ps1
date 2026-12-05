# Re-runs the PostgreSQL and IRDB baselines (needed only when their version or the BI suite changes; RAMSQL builds
# are compared against the newest baseline in results/all_runs.csv). One engine at a time: RAMSQL is stopped, IRDB is
# started only for its own run and stopped afterwards. Keeps the PC awake. About 12 minutes per engine.
#   .\run_baselines.ps1 [-Engines pg,irdb] [-Clients 1,8,32,48] [-Classic]
# Data must already be loaded: load.ps1 -Engine pg, then load.ps1 -Engine irdb (IRDB keeps it on disk).
param([ValidateSet('pg', 'irdb')][string[]]$Engines = @('pg', 'irdb'), [int[]]$Clients = @(1, 8, 32, 48),
      [string]$Duration = '60s', [string]$Warmup = '15s', [switch]$Classic)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\lib.ps1"
Enable-KeepAwake
try {
    Stop-Ramsql
    foreach ($e in $Engines) {
        Write-Host "`n########## $e baseline ##########" -ForegroundColor Cyan
        if ($e -eq 'pg') {
            Stop-Irdb
            if (-not (Test-PostgresUp)) { continue }
        } else {
            Start-Irdb
        }
        try {
            & "$PSScriptRoot\run_load.ps1" -Engine $e -Clients $Clients -Duration $Duration -Warmup $Warmup -Classic:$Classic
        } finally {
            if ($e -eq 'irdb') { Stop-Irdb }
        }
    }
} finally {
    Disable-KeepAwake
}
$cmpArgs = if ($Classic) { @('--variant', 'classic') } else { @() }
& python -I "$Root\results\compare.py" @cmpArgs

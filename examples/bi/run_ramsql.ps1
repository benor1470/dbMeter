# One command for a new RAMSQL build: starts it alone (IRDB stopped), loads the BI data, runs the cache-proof BI mix at
# 1/8/32/48 users plus the read/write test, stops it, then compares it with the stored PostgreSQL/IRDB baselines
# (results/compare.py). Keeps the PC awake while it runs. Takes about 10 minutes.
#   .\run_ramsql.ps1 -Exe ..\..\tools\ramsql-bin\<build>\ramsql.exe [-Label "RAMSQL 0.3.0-beta.4 (abc1234)"]
# Without -Label the name comes from `ramsql --version` (e.g. "RAMSQL 0.3.0-beta.4"); use -Label to tell apart two
# builds of the same version. Extra settings go through to run_load.ps1 (-Clients 8,32 -Duration 30s ...).
param([Parameter(Mandatory)][string]$Exe, [string]$Label = '',
      [int[]]$Clients = @(1, 8, 32, 48), [string]$Duration = '60s', [string]$Warmup = '15s',
      [switch]$Classic, [switch]$NoRw, [switch]$KeepRunning)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\lib.ps1"
$exePath = (Resolve-Path $Exe).Path
if (-not $Label) {
    $v = (& $exePath --version 2>&1 | Select-Object -First 1) -replace '^ramsql\s+', ''
    if (-not $v) { throw "could not read the version from $exePath --version; pass -Label" }
    $Label = "RAMSQL $v"
}
if (-not (Get-ChildItem "$Root\build\bi\sales_*.csv" -ErrorAction SilentlyContinue)) {
    throw "BI data not generated: python -I examples\bi\gen.py"
}
Write-Host "Testing $Label ($exePath)" -ForegroundColor Cyan
Enable-KeepAwake
try {
    Stop-Irdb                                   # give RAMSQL the whole machine; PostgreSQL is only idle
    & "$PSScriptRoot\start_ramsql.ps1" -Exe $exePath
    $sw = [Diagnostics.Stopwatch]::StartNew()
    & "$PSScriptRoot\load.ps1" -Engine ramsql
    Write-Host ("Loaded in {0:n0} s" -f $sw.Elapsed.TotalSeconds)
    $env:RAMSQL_LABEL = $Label
    & "$PSScriptRoot\run_load.ps1" -Engine ramsql -Clients $Clients -Duration $Duration -Warmup $Warmup -Classic:$Classic -NoRw:$NoRw
} finally {
    if (-not $KeepRunning) { Stop-Ramsql }
    Disable-KeepAwake
}
$cmpArgs = @('--engine', $Label) + $(if ($Classic) { @('--variant', 'classic') } else { @() })
& python -I "$Root\results\compare.py" @cmpArgs

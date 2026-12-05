# Runs the BI load tests on ONE engine (start only that server; load its data with load.ps1 first):
#   1. the cache-proof BI mix (19 queries, see common.properties) at each client count, every execution verified
#   2. the read/write invariant test (concurrent transfers + audits that must always see the same total)
# Output: reports/bi/<engine>/<yyyyMMdd-HHmmss>-<variant>/ (logs, checks, one report folder per run), so runs never
# overwrite each other; afterwards results/collect.py adds every run to results/all_runs.csv.
# -Classic runs the pre-2026-12-01 mix (q01..q16 as written, no cache busting) for comparison with old runs.
# RAMSQL: set RAMSQL_LABEL (e.g. "RAMSQL 0.3.0-beta.4") or use run_ramsql.ps1, which does everything.
param([Parameter(Mandatory)][ValidateSet('pg', 'ramsql', 'irdb')][string]$Engine,
      [int[]]$Clients = @(1, 8, 32, 48), [string]$Duration = '60s', [string]$Warmup = '15s', [int]$RwClients = 32,
      [switch]$Classic, [switch]$NoChecks, [switch]$NoRw, [string]$Only = '')
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$variant = if ($Classic) { 'classic' } else { 'cacheproof' }
$out = Join-Path $root ("reports\bi\$Engine\" + (Get-Date -Format 'yyyyMMdd-HHmmss') + "-$variant")
New-Item -ItemType Directory -Force $out | Out-Null
$cfg = Join-Path $PSScriptRoot "$Engine.properties"
$dbmeter = Join-Path $root 'dbmeter.cmd'
if ($Engine -eq 'ramsql') { $env:DBMETER_OPTS = '-Duser.timezone=UTC' }
$classicMix = 'q01_region_quarter,q02_category_pivot,q03_top_products,q04_segment_country_discount,q05_above_avg_customers,' +
    'q06_nested_in,q07_churn_exists,q08_cross_join_grid,q09_store_month_stats,q10_best_store,q11_rank_in_category,' +
    'q12_yoy_category,q13_monthly_active,q14_brand_weekend,q15_union_rollup,q16_store_drilldown'
# IRDB cannot run q05/q09 with any bound parameter, so its cache-proof folder has those two as written (make_nocache.py)
$sqlDir = if ($Classic) { 'sql' } elseif ($Engine -eq 'irdb') { 'sql-nocache-irdb' } else { 'sql-nocache' }
$tags = @('--set', "bi.sql=$sqlDir", '--set', "run.tag.variant=$variant",
          '--set', 'run.tag.dataset=bi-2M-sales', '--set', "run.tag.mix=$(if ($Classic) { 'bi16' } else { 'bi19' })")
if ($sqlDir -eq 'sql-nocache-irdb') { $tags += @('--set', 'run.tag.not_busted=q05;q09') }
$onlyArgs = if ($Only) { @('--only', $Only) } elseif ($Classic) { @('--only', $classicMix) } else { @() }

function Invoke-DbMeter($log, [string[]]$arguments) {
    & $dbmeter @arguments 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath (Join-Path $out $log) | Write-Host
}

Write-Host "Results folder: $out"
if (-not $NoChecks) { Invoke-DbMeter 'checks.txt' @('check', '-c', $cfg, '--junit', "$out\checks.xml") }
foreach ($n in $Clients) {
    Write-Host "`n===== $Engine BI mix ($variant), $n client(s) =====" -ForegroundColor Cyan
    Invoke-DbMeter "bi-$n.txt" (@('load', '-c', $cfg, '--set', "load.threads=$n", '--set', "load.duration=$Duration",
        '--set', "load.warmup=$Warmup", '--run-id', "$variant-bi-$Engine-$n", '--node', 'local', '--out', "$out\bi-$n") + $tags + $onlyArgs)
}
if (-not $NoRw) {
    Write-Host "`n===== $Engine read/write invariant, $RwClients clients =====" -ForegroundColor Cyan
    Invoke-DbMeter 'rw.txt' (@('load', '-c', $cfg, '--only', 'rw_transfer,rw_audit', '--set', "load.threads=$RwClients",
        '--set', 'load.duration=30s', '--set', 'load.warmup=5s', '--run-id', "rw-$Engine", '--node', 'local', '--out', "$out\rw") + $tags[0..3] + @('--set', 'run.tag.dataset=bi-2M-sales', '--set', 'run.tag.mix=rw'))
    Invoke-DbMeter 'rw-final.txt' @('check', '-c', $cfg, '--only', 'z_accounts')
}
& python -I "$root\results\collect.py"

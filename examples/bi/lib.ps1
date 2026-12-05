# Helpers dot-sourced by run_ramsql.ps1 and run_baselines.ps1.
$script:Root = (Resolve-Path "$PSScriptRoot\..\..").Path
$script:IrdbDir = Join-Path $script:Root 'tools\irdb\irdb_files\irdb_core10'

# Keeps Windows from sleeping while this PowerShell process runs (cleared when it exits).
function Enable-KeepAwake {
    if (-not ('DbMeter.Power' -as [type])) {
        Add-Type -Namespace DbMeter -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
    }
    [void][DbMeter.Power]::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
}
function Disable-KeepAwake { if ('DbMeter.Power' -as [type]) { [void][DbMeter.Power]::SetThreadExecutionState([uint32]2147483648) } }

function Wait-Port([int]$Port, [int]$Seconds = 60) {
    for ($i = 0; $i -lt $Seconds; $i++) {
        if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { return $true }
        Start-Sleep 1
    }
    return $false
}

function Stop-Ramsql { Get-Process ramsql -ErrorAction SilentlyContinue | Stop-Process -Force }
function Stop-Irdb { Get-Process irdbServerConsole -ErrorAction SilentlyContinue | Stop-Process -Force }

function Start-Irdb {
    Stop-Irdb
    Start-Process -FilePath (Join-Path $script:IrdbDir 'irdbServerConsole.exe') -ArgumentList 'irdb.ini' `
        -WorkingDirectory $script:IrdbDir -WindowStyle Hidden
    if (-not (Wait-Port 5060)) { throw 'IRDB did not start on port 5060' }
}

function Test-PostgresUp {
    if (-not (Get-NetTCPConnection -LocalPort 5432 -State Listen -ErrorAction SilentlyContinue)) {
        Write-Warning 'PostgreSQL is not listening on 5432.'
        return $false
    }
    return $true
}

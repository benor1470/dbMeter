# Starts a fresh in-memory RAMSQL sized for the BI data (2M sales rows), then load it with: load.ps1 -Engine ramsql
# Table budgets follow CREATE order in load.ps1; every table slot must be listed (padded from --capabilities).
param([string]$Exe = "$PSScriptRoot\..\..\tools\ramsql-bin\beta3-5d41559\ramsql-0.3.0-beta.3-x86_64-windows\ramsql.exe",
      [int]$SalesRows = 2000000, [int]$MaxClients = 56, [string]$Port = '5433', [string]$LogDir = "$PSScriptRoot\..\..\reports\bi\ramsql")
$ErrorActionPreference = 'Stop'
Get-Process ramsql -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 2
New-Item -ItemType Directory -Force $LogDir | Out-Null
#        regions stores categories products customers days   sales        accounts
$rows = @('16', '512', '64', '4096', '131072', '1024', "$SalesRows", '256')
# --table-rows must list exactly one budget per table slot (32 in 0.3.x builds, 8 in 0.4.3): pad to the build's count
$slots = [int]((& $Exe --capabilities | ConvertFrom-Json).tables)
if ($slots -gt $rows.Count) { $rows += @('64') * ($slots - $rows.Count) }
$srvArgs = "--memory --insecure-local --port $Port --max-clients $MaxClients --table-rows $($rows -join ',')"
& $Exe --machine-capacity $srvArgs.Split(' ') | ConvertFrom-Json |
    Select-Object startup_fits, startup_region_bytes, read_workers | Format-List | Out-String | Write-Host
$exe = (Resolve-Path $Exe).Path
Start-Process -FilePath $exe -ArgumentList $srvArgs -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden `
    -RedirectStandardOutput "$LogDir\server.out" -RedirectStandardError "$LogDir\server.err"
for ($i = 0; $i -lt 30 -and -not (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
if (-not (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)) {
    Get-Content "$LogDir\server.err" | Write-Host
    throw "RAMSQL did not start"
}
Write-Host "RAMSQL listening on ${Port}: $srvArgs"

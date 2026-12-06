# Loads build/bi/*.csv (written by gen.py) into one engine, so every engine holds byte-identical data.
#   pg      : schema bi in PostgreSQL (COPY), primary keys, ANALYZE
#   ramsql  : a running RAMSQL (see run.ps1 for its server flags), COPY in 1M-row chunks (tx_writes limit)
#   irdb    : copies schema bi from PostgreSQL with CopyToIrdb into IRDB database bi (load pg first)
# The fingerprint checks (f_*) then prove the data is the same everywhere.
param([Parameter(Mandatory)][ValidateSet('pg', 'ramsql', 'irdb')][string]$Engine,
      [string]$Psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe', [string]$RamsqlPort = '5433')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$data = Join-Path $root 'build\bi'
if (-not $env:PGPASSWORD) { $env:PGPASSWORD = '1' }
$tables = 'regions', 'stores', 'categories', 'products', 'customers', 'days', 'sales', 'accounts'
$ddl = @'
CREATE TABLE regions (id INT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE stores (id INT PRIMARY KEY, region_id INT NOT NULL, name TEXT NOT NULL, size_class TEXT NOT NULL);
CREATE TABLE categories (id INT PRIMARY KEY, name TEXT NOT NULL, dept TEXT NOT NULL);
CREATE TABLE products (id INT PRIMARY KEY, category_id INT NOT NULL, brand TEXT NOT NULL, unit_price_cents INT NOT NULL,
  unit_cost_cents INT NOT NULL, launch_year INT NOT NULL);
CREATE TABLE customers (id INT PRIMARY KEY, segment TEXT NOT NULL, country TEXT NOT NULL, signup_year INT NOT NULL);
CREATE TABLE days (date_key INT PRIMARY KEY, yr INT NOT NULL, qtr INT NOT NULL, mon INT NOT NULL, dow INT NOT NULL,
  is_weekend INT NOT NULL);
CREATE TABLE sales (id BIGINT PRIMARY KEY, date_key INT NOT NULL, store_id INT NOT NULL, product_id INT NOT NULL,
  customer_id INT NOT NULL, quantity INT NOT NULL, discount_pct INT NOT NULL, amount_cents BIGINT NOT NULL,
  cost_cents BIGINT NOT NULL);
CREATE TABLE accounts (id INT PRIMARY KEY, bal_cents BIGINT NOT NULL);
'@

function Invoke-Psql([string]$conn, [string[]]$extra) {
    & $Psql $conn -v ON_ERROR_STOP=1 -q @extra
    if ($LASTEXITCODE) { throw "psql failed: $extra" }
}

switch ($Engine) {
    'pg' {
        $conn = 'host=localhost port=5432 user=postgres dbname=postgres'
        ("DROP SCHEMA IF EXISTS bi CASCADE; CREATE SCHEMA bi; SET search_path TO bi;`n" + $ddl) | & $Psql $conn -v ON_ERROR_STOP=1 -q
        if ($LASTEXITCODE) { throw 'DDL failed' }
        foreach ($t in $tables) {
            $sw = [Diagnostics.Stopwatch]::StartNew()
            Invoke-Psql $conn @('-c', "\copy bi.$t FROM '$data\$t.csv' WITH (FORMAT csv)")
            Write-Host ("{0,-11} {1,6:n1} s" -f $t, $sw.Elapsed.TotalSeconds)
        }
        Invoke-Psql $conn @('-c', 'VACUUM ANALYZE bi.regions, bi.stores, bi.categories, bi.products, bi.customers, bi.days, bi.sales, bi.accounts')
    }
    'ramsql' {
        $env:PGTZ = 'UTC'
        $conn = "host=127.0.0.1 port=$RamsqlPort user=postgres dbname=ramsql sslmode=disable"
        $ddl | & $Psql $conn -v ON_ERROR_STOP=1 -q
        if ($LASTEXITCODE) { throw 'DDL failed' }
        foreach ($t in $tables) {
            $sw = [Diagnostics.Stopwatch]::StartNew()
            $files = if ($t -eq 'sales') { Get-ChildItem "$data\sales_*.csv" | Sort-Object Name } else { Get-Item "$data\$t.csv" }
            foreach ($f in $files) { Invoke-Psql $conn @('-c', "\copy $t FROM '$($f.FullName)' WITH (FORMAT csv)") }
            Write-Host ("{0,-11} {1,6:n1} s" -f $t, $sw.Elapsed.TotalSeconds)
        }
    }
    'irdb' {
        $cp = "$root\build\irdb-jdbc.jar;$root\drivers\jirdb-2025-02-02.jar;$root\drivers\fastutil-8.5.15.jar;$root\drivers\postgresql-42.7.4.jar"
        & java -Xmx8g -cp $cp dbmeter.irdb.CopyToIrdb --source jdbc:postgresql://localhost:5432/postgres --source-user postgres `
            --source-password $env:PGPASSWORD --source-schema bi --target jdbc:irdb://localhost:5060/bi --tables ($tables -join ',') 2>&1 |
            ForEach-Object { "$_" } | Where-Object { $_ -notmatch '(Reading|Writing) Table' } | Write-Host
        if ($LASTEXITCODE) { throw 'CopyToIrdb failed' }
    }
}

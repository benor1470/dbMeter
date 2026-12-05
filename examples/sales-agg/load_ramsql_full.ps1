# Copies the full 5M-row sales-agg dataset from PostgreSQL (schema dbmeter_agg, built by
# `dbmeter check -c examples/sales-agg/postgres.properties`) into a FRESH RAMSQL server with COPY,
# so ramsql-full.properties runs the unchanged PostgreSQL queries on the same data.
#
# RAMSQL needs per-table budgets (a uniform 5M budget for all 32 table slots does not fit in RAM), in
# CREATE order: regions, stores, categories, products, customers, sales.
#   $tr = (@('16','256','64','1024','65536','5000000') + @('64')*26) -join ','
#   ramsql.exe --memory --insecure-local --port 5433 --table-rows $tr
param([string]$RamsqlPort = '5433', [string]$Psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe')
$ErrorActionPreference = 'Stop'
if (-not $env:PGPASSWORD) { $env:PGPASSWORD = '1' }
$pg = 'host=localhost port=5432 user=postgres dbname=postgres'
$rs = "host=127.0.0.1 port=$RamsqlPort user=postgres dbname=ramsql sslmode=disable"

$ddl = @'
CREATE TABLE regions (id INT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE stores (id INT PRIMARY KEY, region_id INT NOT NULL, name TEXT NOT NULL);
CREATE TABLE categories (id INT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE products (id INT PRIMARY KEY, category_id INT NOT NULL, unit_price_cents INT NOT NULL);
CREATE TABLE customers (id INT PRIMARY KEY, segment TEXT NOT NULL);
CREATE TABLE sales (id BIGINT PRIMARY KEY, product_id INT NOT NULL, store_id INT NOT NULL, customer_id INT NOT NULL,
  sale_date DATE NOT NULL, quantity INT NOT NULL, discount_pct INT NOT NULL, amount_cents BIGINT NOT NULL);
'@
$ddl | & $Psql $rs -v ON_ERROR_STOP=1 -q
if ($LASTEXITCODE) { throw "DDL failed" }

# One transaction may write at most ~1M rows (RAMSQL's tx_writes capacity), so COPY in id ranges.
$chunk = 1000000
foreach ($t in 'regions', 'stores', 'categories', 'products', 'customers', 'sales') {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $max = [long](& $Psql $pg -At -c "SELECT COALESCE(MAX(id), 0) FROM dbmeter_agg.$t")
    for ($lo = 0L; $lo -lt $max; $lo += $chunk) {
        $tmp = Join-Path ([IO.Path]::GetTempPath()) "dbmeter_agg_$t.csv"
        & $Psql $pg -v ON_ERROR_STOP=1 -q -c "\copy (SELECT * FROM dbmeter_agg.$t WHERE id > $lo AND id <= $($lo + $chunk) ORDER BY id) TO '$tmp' WITH (FORMAT csv)"
        if ($LASTEXITCODE) { throw "export $t failed" }
        & $Psql $rs -v ON_ERROR_STOP=1 -q -c "\copy $t FROM '$tmp' WITH (FORMAT csv)"
        if ($LASTEXITCODE) { throw "import $t failed" }
        Remove-Item $tmp
    }
    $n = & $Psql $rs -At -c "SELECT COUNT(*) FROM $t"
    Write-Host ("{0,-10} {1,9} rows  {2,6:n1} s" -f $t, $n, $sw.Elapsed.TotalSeconds)
}

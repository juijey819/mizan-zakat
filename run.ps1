$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/scripts/bootstrap.ps1"
if (-not $env:ZAKAT_DB) {
    & $Python -m scripts.seed_prices --if-empty | Out-Null
}
$bindAddress = if ($env:HOST) { $env:HOST } else { '127.0.0.1' }
$portNumber = if ($env:PORT) { $env:PORT } else { '8000' }
$env:ZAKAT_PREWARM = '1'
& $Python -m uvicorn zakat.api:APP --host $bindAddress --port $portNumber
exit $LASTEXITCODE

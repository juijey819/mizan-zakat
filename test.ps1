$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/scripts/bootstrap.ps1" -Test
& $Python -m scripts.test_native
exit $LASTEXITCODE

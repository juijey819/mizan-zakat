param([switch]$Test)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:PYTHONUTF8 = '1'
$jdks = @(Get-ChildItem "$env:ProgramFiles\Eclipse Adoptium\jdk-8*" -Directory -ErrorAction SilentlyContinue)
if ($env:JAVA_HOME -and (Test-Path "$env:JAVA_HOME\bin\javac.exe")) { $jdks = @((Get-Item $env:JAVA_HOME)) + $jdks }
foreach ($jdk in $jdks) {
    $ErrorActionPreference = 'Continue'
    $version = & "$($jdk.FullName)\bin\java.exe" -version 2>&1 | Out-String
    $ErrorActionPreference = 'Stop'
    if ($version -match '"1\.8\.') { $env:PATH = "$($jdk.FullName)\bin;$env:PATH"; break }
}
if (!(Test-Path .venv-win/Scripts/python.exe)) {
    & py -3.12 -m venv .venv-win
    if ($LASTEXITCODE) { throw 'Python 3.12 diperlukan.' }
}
$script:Python = (Resolve-Path .venv-win/Scripts/python.exe).Path
$requirements = if ($Test) { 'requirements-test.txt' } else { 'requirements.txt' }
& $Python -m pip install --disable-pip-version-check -r $requirements
if ($LASTEXITCODE) { throw 'Instalasi dependensi gagal.' }
& $Python scripts/prepare.py
if ($LASTEXITCODE) { throw 'Penyiapan Pellet gagal. Pasang JDK 8 dan arahkan JAVA_HOME ke folder JDK 8.' }

# Builds the tiny web installer:  installer\Bayannor-Kontho-Web-Setup.exe  (a few MB)
# 1) Run RUN_ME.bat (makes installer\Bayannor-Kontho-Windows-Setup-x64.exe)  2) upload that file somewhere with a DIRECT link
#    (e.g. a GitHub Release)  3) run:   .\make_stub.ps1 -Url "https://github.com/YOU/REPO/releases/download/v1.0/Bayannor-Kontho-Windows-Setup-x64.exe"
param([Parameter(Mandatory = $true)][string]$Url)
$ErrorActionPreference = "Stop"; Set-Location $PSScriptRoot
$full = Join-Path $PSScriptRoot "installer\Bayannor-Kontho-Windows-Setup-x64.exe"
if (-not (Test-Path $full)) { throw "Build the full installer first (RUN_ME.bat)." }
$iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup not found (RUN_ME.bat installs it)." }
$sha = (Get-FileHash -Algorithm SHA256 $full).Hash.ToLower()
& $iscc "/DFullUrl=$Url" "/DFullSha=$sha" stub.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed." }
$out = Join-Path $PSScriptRoot "installer\Bayannor-Kontho-Web-Setup.exe"
Write-Host ("DONE: $out  (" + [math]::Round((Get-Item $out).Length / 1MB, 1) + " MB)  -> give THIS file to clients") -ForegroundColor Green
Write-Host "The full installer must stay online at the link you gave; do not change it after this (its SHA-256 is checked)."

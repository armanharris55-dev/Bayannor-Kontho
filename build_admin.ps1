# Builds the PRIVATE admin installer:  installer\Bayannor-Kontho-Admin-Windows-Setup-x64.exe
# Keep that file on your own devices only. It is NOT built by GitHub and must never be uploaded.
#   powershell -ExecutionPolicy Bypass -File .\build_admin.ps1
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
$f = Join-Path $PSScriptRoot "bayannor_kontho\_admin_build.py"
if (-not (Test-Path $f)) {
    Write-Host "No admin password file yet. Choose the admin password now (it is stored only as a salted hash, never as text)." -ForegroundColor Yellow
    $py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "py" }
    & $py tools\make_admin_secret.py
    if ($LASTEXITCODE -ne 0) { throw "Could not create the admin password file." }
}
& (Join-Path $PSScriptRoot "build_all.ps1") -Admin

# Bayannor Kontho - one-click release.  Run it from this folder:   .\release.ps1        (or  .\release.ps1 -Version 2.5  to choose the number)
# 1) copies this new code over C:\Users\<you>\Desktop\july36   2) picks the next version number   3) builds + installs   4) asks you to test   5) pushes to GitHub and tags it
param([string]$Version = "")
$ErrorActionPreference = "Stop"
Set-ExecutionPolicy -Scope Process Bypass -Force
$src = $PSScriptRoot
$dst = Join-Path $env:USERPROFILE "Desktop\july36"
if (-not (Test-Path $dst)) { throw "Desktop\july36 folder not found: $dst" }
$gh = Get-ChildItem "$env:LOCALAPPDATA\GitHubDesktop\app-*\resources\app\git\cmd" -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
if ($gh) { $env:Path += ";" + $gh.FullName }
Get-Process BayannorKontho, July36, python -ErrorAction SilentlyContinue | Stop-Process -Force

# 1) new code -> Desktop\july36 (your .git, .venv, models and old builds are left alone)
Write-Host "Copying the new code..." -ForegroundColor Cyan
robocopy $src $dst /E /XD .git .venv dist build installer models __pycache__ /XF release.ps1 *.pyc july36.ico build_log.txt /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "copy failed (robocopy code $LASTEXITCODE)" }
Set-Location $dst
if (-not (Select-String -Path "july36\ui\toolbar.py" -Pattern "class DockTab" -Quiet)) { throw "new UI code did not arrive" }
if (-not (Select-String -Path "july36\app.py" -Pattern "set_mode" -Quiet)) { throw "app.py looks old" }

# 2) version = last release + 0.1 (the number must grow every release, or nobody gets the update)
if (-not $Version) {
    git fetch --tags 2>$null | Out-Null
    $last = git tag -l "v*" --sort=-v:refname | Select-Object -First 1
    if ($last -match '^v(\d+)\.(\d+)') { $Version = "$($Matches[1]).$([int]$Matches[2] + 1)" } else { $Version = "2.4" }
    Write-Host "Last release: $last  ->  new version: $Version" -ForegroundColor Yellow
}
$ver = $Version
(Get-Content "july36\__init__.py" -Encoding UTF8) -replace 'VERSION\s*=\s*"[^"]*"', "VERSION = `"$ver`"" | Set-Content "july36\__init__.py" -Encoding UTF8
(Get-Content "setup.iss" -Encoding UTF8) -replace '(#define\s+MyAppVersion\s+)"[^"]*"', "`$1`"$ver`"" | Set-Content "setup.iss" -Encoding UTF8

# 3) build + install
$started = Get-Date
.\build_all.ps1
$exe = Get-Item ".\installer\Bayannor-Kontho-Windows-Setup-x64.exe"
if ($exe.LastWriteTime -lt $started) { throw "The installer was not rebuilt" }
$p = Start-Process $exe.FullName -PassThru
$p.WaitForExit()

# 4) test (a message box, because Bayannor Kontho's Bangla keyboard would turn a typed 'yes' into Bangla letters)
Add-Type -AssemblyName PresentationFramework
$msg = "Bayannor Kontho version $ver is installed.`n`nCheck:`n1) Settings (bottom-left of the toolbar) looks like the new design and says Version $ver`n2) Hold the hotkey, speak: a 'Typing...' pill appears with an X - press X, nothing is typed`n3) Mode button: Cloud / Offline`n4) Gemini AI > Test key`n`nAll good? Press YES to publish on GitHub. Otherwise NO."
$r = [System.Windows.MessageBox]::Show($msg, "Bayannor Kontho release", "YesNo", "Question")
if ($r -ne "Yes") { Write-Host "Not uploaded." -ForegroundColor Yellow; return }

# 5) GitHub
git add -A
git commit -m "Release v$ver (new look, close button on Typing pill, faster voice typing, start-up screen)"
if ($LASTEXITCODE -ne 0) { throw "git commit failed" }
git push origin main
if ($LASTEXITCODE -ne 0) { throw "git push failed" }
git tag "v$ver"
git push origin "v$ver"
Start-Process "https://github.com/armanharris55-dev/Bayannor-Kontho/actions"
Write-Host "Done. Watch the build on the Actions page; the release appears in 10-20 minutes." -ForegroundColor Green

# July36: one-shot builder. Installs Python + Inno Setup (if missing), all libraries,
# then builds installer\July36-Windows-Setup-x64.exe. Messages are ASCII on purpose (safe on every Windows console).
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
try { Start-Transcript -Path (Join-Path $PSScriptRoot "build_log.txt") -Force | Out-Null } catch {}

function Step($t) { Write-Host ""; Write-Host "==== $t" -ForegroundColor Green }
function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function Run($exe, $argList) {
    & $exe @argList
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE): $exe $($argList -join ' ')" }
}
function Winget-Install($id) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "winget not found. Install '$id' by hand (python.org / jrsoftware.org/isdl.php) and run this file again."
    }
    Run "winget" @("install", "-e", "--id", $id, "--silent", "--accept-package-agreements", "--accept-source-agreements")
    Refresh-Path
}

try {
    # ---------- 1. Python 3.11 / 3.12 ----------
    Step "1/6  Checking Python"
    function Find-Python {
        foreach ($v in @("3.11", "3.12")) {
            if (Get-Command py -ErrorAction SilentlyContinue) {
                & py "-$v" -c "import sys" 2>$null
                if ($LASTEXITCODE -eq 0) { return @("py", "-$v") }
            }
        }
        foreach ($p in @("$env:LOCALAPPDATA\Programs\Python\Python311\python.exe", "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe")) {
            if (Test-Path $p) { return ,@($p) }
        }
        return $null
    }
    $py = Find-Python
    if (-not $py) {
        Write-Host "Python 3.11 not found. Installing it (one time)..."
        Winget-Install "Python.Python.3.11"
        $py = Find-Python
        if (-not $py) { throw "Python installed but not found. Close this window, open again and re-run." }
    }
    Write-Host ("Using: " + ($py -join " "))

    # ---------- 2. Inno Setup ----------
    Step "2/6  Checking Inno Setup"
    function Find-Iscc {
        foreach ($p in @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe")) {
            if (Test-Path $p) { return $p }
        }
        return $null
    }
    $iscc = Find-Iscc
    if (-not $iscc) {
        Write-Host "Inno Setup not found. Installing it (one time)..."
        Winget-Install "JRSoftware.InnoSetup"
        $iscc = Find-Iscc
        if (-not $iscc) { throw "Inno Setup installed but ISCC.exe not found. Re-run this file." }
    }
    Write-Host "Using: $iscc"

    # ---------- 3. Virtual environment + libraries ----------
    Step "3/6  Creating environment and installing libraries (takes a few minutes the first time)"
    $pyArgs = @(); if ($py.Length -gt 1) { $pyArgs = $py[1..($py.Length - 1)] }
    if (-not (Test-Path ".venv\Scripts\python.exe")) { Run $py[0] ($pyArgs + @("-m", "venv", ".venv")) }
    $vpy = (Resolve-Path ".venv\Scripts\python.exe").Path
    Run $vpy @("-m", "pip", "install", "--upgrade", "pip", "-q")
    Run $vpy @("-m", "pip", "install", "-r", "requirements.txt")
    # faster-whisper is installed WITHOUT its dependencies "av" (28 MB) and "onnxruntime" (16 MB): July36 does not need them
    # (stubs\av replaces PyAV, silence trimming replaces the Silero VAD). This is what keeps the installer small.
    Run $vpy @("-m", "pip", "install", "--no-deps", "faster-whisper")
    # (pip only warns when they are not installed; PowerShell would treat that warning as an error, so errors are relaxed here)
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    & $vpy -m pip uninstall -y av onnxruntime PyQt6-WebEngine PyQt6-WebEngine-Qt6 2>&1 | Out-Null
    $ErrorActionPreference = $oldEap; $global:LASTEXITCODE = 0

    # ---------- 4. Icon ----------
    Step "4/6  Making icon"
    Run $vpy @("main.py", "--make-icon")
    if (-not (Test-Path "july36.ico")) { throw "july36.ico was not created." }

    # ---------- 5. App build (PyInstaller) ----------
    Step "5/6  Building the app (PyInstaller)"
    if (Test-Path "dist") { Remove-Item "dist" -Recurse -Force }
    if (Test-Path "build") { Remove-Item "build" -Recurse -Force }
    Run $vpy @("-m", "PyInstaller", "--noconfirm", "--noconsole", "--name", "July36", "--icon", "july36.ico",
        "--paths", "stubs", "--add-data", "assets;assets",
        "--collect-all", "faster_whisper", "--collect-all", "ctranslate2", "--collect-all", "sentencepiece",
        "--exclude-module", "onnxruntime", "--exclude-module", "PyQt6.QtWebEngineWidgets", "--exclude-module", "PyQt6.QtWebEngineCore", "--exclude-module", "hf_xet", "--exclude-module", "tkinter", "--exclude-module", "matplotlib",
        "--exclude-module", "scipy", "--exclude-module", "pandas", "--exclude-module", "IPython", "--exclude-module", "pytest", "main.py")

    # ---------- 5b. Trim files the app never uses (smaller installer) ----------
    Step "5b/6  Trimming unused files"
    function Sz($p) { [math]::Round(((Get-ChildItem $p -Recurse -File | Measure-Object Length -Sum).Sum) / 1MB, 1) }
    $root = Join-Path $PSScriptRoot "dist\July36"; $before = Sz $root
    $names = @("opengl32sw.dll", "d3dcompiler_47.dll", "Qt6Pdf.dll", "qsvg.dll", "qpdf.dll", "qsvgicon.dll", "qtiff.dll", "qwebp.dll", "qicns.dll", "qtga.dll", "qwbmp.dll",
               "Qt6Quick.dll", "Qt6Qml.dll", "Qt6QmlModels.dll", "silero_vad_v6.onnx", "silero_vad.onnx", "libportaudio32bit.dll", "libportaudio32bit-asio.dll", "libportaudio64bit-asio.dll", "libportaudioarm64.dll", "libportaudioarm64-asio.dll", "libportaudio.dylib")
    foreach ($n in $names) { Get-ChildItem $root -Recurse -File -Filter $n -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue }
    Get-ChildItem $root -Recurse -Directory -Filter "translations" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Get-ChildItem $root -Recurse -Directory -Filter "tests" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host ("App folder: $before MB -> " + (Sz $root) + " MB")
    if (Test-Path "models") { Copy-Item "models" "dist\July36\models" -Recurse -Force }

    # ---------- 6. Installer (Inno Setup) ----------
    Step "6/6  Building installer"
    Run $iscc @("setup.iss")

    $exe = Join-Path $PSScriptRoot "installer\July36-Windows-Setup-x64.exe"
    if (-not (Test-Path $exe)) { throw "Installer was not created." }
    $mb = [math]::Round((Get-Item $exe).Length / 1MB, 1)
    Write-Host ""
    Write-Host "DONE. $exe  ($mb MB)" -ForegroundColor Green
    Write-Host "Upload this .exe to GitHub Releases (Cloudflare Pages limit is 25 MiB)."
    Write-Host "For a tiny file to hand to clients, upload it first, then run:  .\\make_stub.ps1 -Url <direct download link>"
    Start-Process explorer.exe (Join-Path $PSScriptRoot "installer")
}
catch {
    Write-Host ""
    Write-Host "FAILED: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Copy the red text above and send it to me."
}
Write-Host ""
try { Stop-Transcript | Out-Null } catch {}
Write-Host "A full log was saved to build_log.txt in this folder."
Read-Host "Press Enter to close"

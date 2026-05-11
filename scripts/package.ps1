# Build + nettoyage + zip pour distribution
# Usage : powershell -ExecutionPolicy Bypass -File scripts\package.ps1

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "[1/5] Régénération de l'icône..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" "scripts\make_icon.py"

Write-Host "[2/5] Build PyInstaller..." -ForegroundColor Cyan
if (Test-Path "build") { Remove-Item "build" -Recurse -Force }
if (Test-Path "dist\Whisper") { Remove-Item "dist\Whisper" -Recurse -Force }
& ".\.venv\Scripts\pyinstaller.exe" "Whisper.spec" --noconfirm
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

Write-Host "[3/5] Suppression des doublons NVIDIA..." -ForegroundColor Cyan
if (Test-Path "dist\Whisper\_internal\nvidia") {
    Remove-Item "dist\Whisper\_internal\nvidia" -Recurse -Force
    Write-Host "  - removed _internal/nvidia/ (duplicates)" -ForegroundColor Gray
}

Write-Host "[4/5] Stats..." -ForegroundColor Cyan
$size = (Get-ChildItem "dist\Whisper" -Recurse | Measure-Object -Property Length -Sum).Sum
Write-Host ("  Whisper/ : {0:N0} MB" -f ($size / 1MB))

Write-Host "[5/5] Zip..." -ForegroundColor Cyan
$ts = Get-Date -Format "yyyyMMdd"
$zip = "dist\Whisper-$ts.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path "dist\Whisper", "dist\Whisper-Launcher.bat", "dist\README.md" -DestinationPath $zip
$zsize = (Get-Item $zip).Length
Write-Host ("  → {0} ({1:N0} MB)" -f $zip, ($zsize / 1MB)) -ForegroundColor Green

Write-Host ""
Write-Host "✓ Build complet" -ForegroundColor Green

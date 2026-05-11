# Crée un raccourci Windows pour Wisper.exe sur le Bureau et dans le menu Démarrer.
# Usage : clic droit -> Exécuter avec PowerShell

$ErrorActionPreference = 'Stop'

# Localise dist\Wisper depuis le script
$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root 'dist\Wisper\Wisper.exe'
$icon = Join-Path $root 'assets\wisper.ico'

if (-not (Test-Path $exe)) {
    Write-Error "Wisper.exe introuvable à $exe. Build d'abord avec : .venv\Scripts\pyinstaller.exe Wisper.spec --noconfirm"
}

function New-Shortcut {
    param(
        [Parameter(Mandatory)] [string]$LinkPath,
        [Parameter(Mandatory)] [string]$Target,
        [string]$IconPath
    )
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($LinkPath)
    $sc.TargetPath = $Target
    $sc.WorkingDirectory = (Split-Path -Parent $Target)
    $sc.WindowStyle = 1
    $sc.Description = "Wisper Home Made — dictée vocale locale"
    if ($IconPath -and (Test-Path $IconPath)) { $sc.IconLocation = $IconPath }
    $sc.Save()
    Write-Host "→ $LinkPath" -ForegroundColor Green
}

$desktop = [Environment]::GetFolderPath('Desktop')
$startMenu = [Environment]::GetFolderPath('Programs')

New-Shortcut -LinkPath (Join-Path $desktop 'Wisper.lnk') -Target $exe -IconPath $icon
New-Shortcut -LinkPath (Join-Path $startMenu 'Wisper.lnk') -Target $exe -IconPath $icon

Write-Host ""
Write-Host "Raccourcis créés. Tu peux maintenant lancer Wisper depuis le Bureau ou le menu Démarrer." -ForegroundColor Cyan

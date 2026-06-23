# Build + nettoyage + zip pour distribution.
# Usage (build CPU, léger, recommandé pour un PC sans carte NVIDIA) :
#     powershell -ExecutionPolicy Bypass -File scripts\package.ps1
# Usage (build GPU, embarque les DLL CUDA, ~1,2 Go) :
#     powershell -ExecutionPolicy Bypass -File scripts\package.ps1 -Gpu

param(
    [switch]$Gpu
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$py = ".\.venv\Scripts\python.exe"

if ($Gpu) {
    $env:WHISPER_CPU_ONLY = '0'
    Write-Host "Mode build : GPU (DLL CUDA embarquées)" -ForegroundColor Yellow
} else {
    $env:WHISPER_CPU_ONLY = '1'
    Write-Host "Mode build : CPU (léger, aucun GPU requis)" -ForegroundColor Yellow
}

Write-Host "[1/6] Icône..." -ForegroundColor Cyan
& $py -c "import PIL"
if ($LASTEXITCODE -eq 0) {
    & $py "scripts\make_icon.py"
} else {
    Write-Host "  - Pillow absent, on garde l'icône déjà versionnée (assets\whisper.ico)" -ForegroundColor Gray
}

Write-Host "[2/6] Build PyInstaller..." -ForegroundColor Cyan
if (Test-Path "build") { Remove-Item "build" -Recurse -Force }
if (Test-Path "dist\Whisper") { Remove-Item "dist\Whisper" -Recurse -Force }
& ".\.venv\Scripts\pyinstaller.exe" "Whisper.spec" --noconfirm
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

Write-Host "[3/6] Nettoyage des doublons NVIDIA..." -ForegroundColor Cyan
if (Test-Path "dist\Whisper\_internal\nvidia") {
    Remove-Item "dist\Whisper\_internal\nvidia" -Recurse -Force
    Write-Host "  - removed _internal/nvidia/ (doublons)" -ForegroundColor Gray
} else {
    Write-Host "  - rien à nettoyer" -ForegroundColor Gray
}

# Build CPU : le binaire ne contient pas les DLL CUDA, donc on fige device="cpu"
# dans la config embarquée (honnête, et évite toute sonde CUDA au démarrage).
if (-not $Gpu) {
    $bundledCfg = Join-Path (Get-Location) "dist\Whisper\_internal\config.toml"
    if (Test-Path $bundledCfg) {
        # IMPORTANT : écrire en UTF-8 SANS BOM. PowerShell 5.1 `Set-Content
        # -Encoding utf8` ajoute un BOM que tomllib refuse de parser au runtime.
        $cfgTxt = [System.IO.File]::ReadAllText($bundledCfg)
        $cfgTxt = $cfgTxt -replace 'device = "auto"','device = "cpu"'
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($bundledCfg, $cfgTxt, $utf8NoBom)
        Write-Host "  - config embarquée figée sur device=cpu (UTF-8 sans BOM)" -ForegroundColor Gray
    }
}

Write-Host "[4/6] Stats..." -ForegroundColor Cyan
$size = (Get-ChildItem "dist\Whisper" -Recurse | Measure-Object -Property Length -Sum).Sum
Write-Host ("  Whisper/ : {0:N0} Mo" -f ($size / 1MB))

Write-Host "[5/6] Génération du LISEZMOI..." -ForegroundColor Cyan
$readme = @"
Whisper Home Made — dictée vocale 100% locale
==============================================

INSTALLATION (aucune installation de Python nécessaire) :

1. Décompresse entièrement ce dossier où tu veux
   (par ex. dans Documents). Garde le dossier "Whisper" intact :
   l'exécutable a besoin des fichiers à côté de lui.

2. Ouvre le dossier "Whisper" et double-clique sur "Whisper.exe".
   (Windows peut afficher un avertissement « éditeur inconnu » :
    clique sur "Informations complémentaires" puis "Exécuter quand même".)

3. Au premier lancement, l'app télécharge une seule fois le modèle de
   reconnaissance vocale (connexion Internet requise, quelques minutes).
   Ensuite, tout fonctionne hors-ligne.

UTILISATION :

- Une icône apparaît en bas à droite (barre des tâches, près de l'horloge).
- Appuie sur Ctrl+Espace, parle, ré-appuie sur Ctrl+Espace : le texte
  s'écrit tout seul dans la fenêtre active.
- Esc pendant l'enregistrement annule.
- Clique sur l'icône pour ouvrir les Paramètres (raccourci, langue, modèle…).

CETTE VERSION fonctionne sur le processeur (CPU) : pas besoin de carte
graphique. C'est un peu plus lent qu'avec un GPU mais ça marche partout.
Si la transcription est trop lente, choisis un modèle plus petit
(Small ou Base) dans Paramètres -> Modes.

Tout est 100% local : aucune donnée vocale ne quitte ton PC.
"@
[System.IO.File]::WriteAllText(
    (Join-Path (Get-Location) "dist\LISEZMOI.txt"),
    $readme,
    (New-Object System.Text.UTF8Encoding($false)))

Write-Host "[6/6] Zip..." -ForegroundColor Cyan
$ts = Get-Date -Format "yyyyMMdd"
$suffix = if ($Gpu) { "gpu" } else { "cpu" }
$zip = "dist\Whisper-$suffix-$ts.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path "dist\Whisper", "dist\LISEZMOI.txt" -DestinationPath $zip
$zsize = (Get-Item $zip).Length
Write-Host ("  -> {0} ({1:N0} Mo)" -f $zip, ($zsize / 1MB)) -ForegroundColor Green

Write-Host ""
Write-Host "Build complet. Envoie le fichier $zip à la destinataire." -ForegroundColor Green

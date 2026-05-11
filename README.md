# Whisper Home Made

> **L'alternative gratuite et 100% locale aux dictées vocales IA payantes.**
> Maintiens une touche, parle, le texte est tapé dans la fenêtre active. Aucun abonnement, aucun cloud, aucune donnée envoyée nulle part.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()
[![Free](https://img.shields.io/badge/price-FREE-brightgreen.svg)]()

## Pourquoi ce projet ?

Les dictées vocales IA modernes (Wispr Flow, SuperWhisper, Aiko, Dragon, etc.) sont **excellentes** mais elles ont toutes un ou plusieurs de ces inconvénients :

| Service | Prix | Cloud ? | Plateforme |
|---|---|---|---|
| **Wispr Flow** | ~12 $/mois | ✅ Oui | Windows / Mac |
| **SuperWhisper** | ~8.49 $/mois | ❌ Local | Mac uniquement |
| **Aiko** | Achat unique | ❌ Local | Mac uniquement |
| **Dragon NaturallySpeaking** | 200-500 $ | ✅/❌ | Windows |
| **Windows Voice Access** | Gratuit | ✅ Oui | Windows (qualité limitée) |
| **🟢 Whisper Home Made** | **Gratuit** | **❌ 100% local** | **Windows** |

**Whisper Home Made** fait tourner [Whisper d'OpenAI](https://github.com/openai/whisper) (le modèle de transcription open-source state-of-the-art) directement sur ton GPU NVIDIA, via le moteur ultra-rapide [faster-whisper](https://github.com/SYSTRAN/faster-whisper). Tu obtiens une qualité de transcription comparable (voire supérieure) aux services payants, avec **zéro abonnement** et **zéro fuite de données**.

> 💡 Le nom "Whisper Home Made" est volontaire : c'est ton propre Whisper, fait maison, qui tourne chez toi.

## Fonctionnalités

- 🔒 **100% local** : aucune donnée ne quitte ta machine
- 💸 **Gratuit à vie** : pas d'abonnement, pas de freemium
- ⚡ **Rapide** : modèle `large-v3-turbo` sur GPU = transcription quasi-instantanée
- 🌍 **Multilingue** : français, anglais, et toutes les langues supportées par Whisper
- 🎯 **Précis** : qualité state-of-the-art (le modèle Whisper d'OpenAI)
- 💻 **Universel** : fonctionne dans n'importe quelle fenêtre Windows (navigateur, mail, IDE, jeu…)
- 🎛️ **Configurable** : raccourci, modèle, langue, mode, son… tout est ajustable
- 🪟 **Overlay discret** pendant l'enregistrement
- 📜 **Historique** des dernières transcriptions
- 🔁 **Réinjection rapide** du dernier texte (raccourci dédié)
- 🚀 **Démarrage automatique** avec Windows (optionnel)

## Démo

> *(À venir : un GIF de démonstration sera ajouté ici.)*

## Prérequis

- **Windows 10/11**
- **Python 3.10+** ([télécharger ici](https://www.python.org/downloads/))
- **GPU NVIDIA** (recommandé) avec 4+ Go de VRAM pour utiliser le modèle `large-v3-turbo`. Une CPU récente fonctionne aussi avec un modèle plus petit (`small`, `base`).
- Un microphone

> Pas besoin d'installer CUDA Toolkit ou cuDNN à la main : les wheels Python `nvidia-cublas-cu12` et `nvidia-cudnn-cu12` embarquent les bibliothèques nécessaires.

## Installation

```powershell
# 1. Cloner le dépôt
git clone https://github.com/Fuydi0/whisper-home-made.git
cd whisper-home-made

# 2. Créer un environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Installer les dépendances
pip install -r requirements.txt
```

## Lancement

```powershell
python whisper_main.py
```

Au premier lancement, le modèle configuré (`large-v3-turbo` par défaut, ~1.5 Go) est téléchargé automatiquement dans le cache HuggingFace.

## Usage

1. Lance l'application : une icône apparaît dans le system tray.
2. Maintiens (ou appuie sur, selon le mode) **`Ctrl+Space`**
3. Parle.
4. Relâche → le texte transcrit est tapé dans la fenêtre active.

| Touche | Action |
|---|---|
| `Ctrl+Space` | Push-to-talk (configurable) |
| `Esc` | Annule l'enregistrement en cours |
| `F9` | Réinjecte la dernière transcription |

## Configuration

Toute la configuration se trouve dans [`config.toml`](config.toml). Sections principales :

### `[hotkey]`
- `key` : touche push-to-talk (`ctrl+space`, `f8`, `f9`, lettre, combo…)
- `mode` : `toggle` (appui = démarre, ré-appui = stoppe) ou `hold` (maintien)
- `cancel_key` : touche pour annuler (défaut `esc`)
- `reinject_key` : touche pour réinjecter le dernier texte (défaut `f9`)

### `[model]`
- `name` : `tiny`, `base`, `small`, `medium`, `large-v3`, `large-v3-turbo`, `distil-large-v3`
- `device` : `cuda` ou `cpu`
- `compute_type` : `float16` (GPU rapide), `int8` (CPU économe), `float32` (qualité max)
- `language` : code ISO (`fr`, `en`, `es`…) ou vide pour auto-détection
- `beam_size` : qualité vs vitesse (5 = bon compromis)

### `[audio]`
- `samplerate` : 16000 Hz (recommandé pour Whisper)
- `channels` : 1 (mono)

### `[vad]`
- `enabled` : active la détection de voix Silero
- `threshold` : sensibilité (0.0 à 1.0)
- `min_silence_ms` : durée de silence avant fin de segment

### `[inject]`
- `method` : `clipboard` (fiable Unicode) ou `unicode` (SendInput direct)
- `keep_in_clipboard` : conserver le texte dans le presse-papiers après injection

### `[runtime]`
- `warmup_on_start` : précharger le modèle au démarrage
- `beep` : sons de feedback start/stop
- `autostart` : démarrer avec Windows
- `history_max` : nombre de transcriptions conservées dans l'historique

## Architecture

```
whisper_main.py       # Entry point (gestion crash + redirection stdio)
config.toml           # Configuration utilisateur
src/
├── app.py            # App principale (PySide6)
├── audio.py          # Capture audio (sounddevice)
├── transcribe.py     # Transcription (faster-whisper)
├── inject.py         # Injection texte (clipboard / SendInput)
├── config.py         # Lecture/écriture config.toml
├── cuda_paths.py     # Setup PATH pour DLL CUDA bundlées
├── history.py        # Historique des transcriptions
├── logger.py         # Logging
├── autostart.py      # Démarrage automatique Windows
├── sounds.py         # Sons feedback
├── models_catalog.py # Catalogue modèles Whisper disponibles
├── paths.py          # Chemins utilisateur
└── ui/               # Interface graphique
    ├── tray.py       # Icône system tray
    ├── overlay.py    # Overlay visuel pendant enregistrement
    ├── settings.py   # Fenêtre de paramètres
    └── pages/        # Pages des paramètres
assets/whisper.ico    # Icône application
sounds/               # Sons de feedback (start.wav, stop.wav)
scripts/              # Scripts PowerShell (install raccourci, packaging)
```

## Build standalone (PyInstaller)

Pour générer un `.exe` autonome qui ne nécessite pas Python installé :

```powershell
.\scripts\package.ps1
```

L'exécutable est généré dans `dist/Whisper/Whisper.exe`.

## Troubleshooting

**Le modèle ne se charge pas / erreur CUDA**
- Vérifie que tu as bien un GPU NVIDIA avec drivers à jour
- Tu peux basculer en CPU dans `config.toml` : `device = "cpu"`, `compute_type = "int8"`
- Utilise un modèle plus léger : `name = "small"` ou `"base"`

**Le micro n'est pas détecté**
- Va dans Paramètres Windows → Confidentialité → Microphone et autorise l'accès
- Vérifie le bon périphérique dans les paramètres son Windows

**Le texte ne s'injecte pas**
- Certaines applications (jeux en plein écran, apps avec antitriche) bloquent l'injection
- Essaie de basculer `inject.method` entre `clipboard` et `unicode`

**Le hotkey ne répond pas**
- Une autre app utilise peut-être déjà ce raccourci ; change `hotkey.key` dans `config.toml`

**Logs et crash reports**
- Tu trouveras les logs dans `%USERPROFILE%\.whisper-home-made\` (`stdio.log`, `crash.log`)

## Contribuer

Les contributions sont les bienvenues ! N'hésite pas à ouvrir une [issue](https://github.com/Fuydi0/whisper-home-made/issues) pour signaler un bug ou proposer une fonctionnalité, ou à soumettre une [pull request](https://github.com/Fuydi0/whisper-home-made/pulls).

## Licence

[MIT](LICENSE) — Timo Cacheux, 2026.

Tu peux utiliser, modifier, redistribuer ce projet librement, y compris à des fins commerciales. Aucune obligation, juste créditer l'auteur original.

## Crédits

Construit avec :
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — moteur Whisper accéléré
- [Silero VAD](https://github.com/snakers4/silero-vad) — détection d'activité vocale
- [PySide6](https://wiki.qt.io/Qt_for_Python) — interface graphique
- [sounddevice](https://python-sounddevice.readthedocs.io/) — capture audio
- [pynput](https://pynput.readthedocs.io/) — gestion du clavier global

Et bien sûr, [Whisper d'OpenAI](https://github.com/openai/whisper) qui rend tout ça possible.

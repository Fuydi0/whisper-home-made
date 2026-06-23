# Whisper Home Made

> **L'alternative gratuite et 100% locale aux dictées vocales IA payantes.**
> Appuie sur une touche, parle, le texte est tapé dans la fenêtre active. Aucun abonnement, aucun cloud, aucune donnée envoyée nulle part.

[![Python](https://img.shields.io/badge/Python-3.10%E2%80%933.12-blue.svg)](https://www.python.org/)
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

**Whisper Home Made** fait tourner [Whisper d'OpenAI](https://github.com/openai/whisper) (le modèle de transcription open-source state-of-the-art) directement sur ta machine, via le moteur ultra-rapide [faster-whisper](https://github.com/SYSTRAN/faster-whisper). L'app utilise **automatiquement ta carte graphique NVIDIA si tu en as une**, sinon elle tourne sur le **processeur (CPU)** — donc elle fonctionne sur n'importe quel PC Windows. Tu obtiens une qualité de transcription comparable (voire supérieure) aux services payants, avec **zéro abonnement** et **zéro fuite de données**.

> 💡 Le nom « Whisper Home Made » est volontaire : c'est ton propre Whisper, fait maison, qui tourne chez toi.

## Fonctionnalités

- 🔒 **100% local** : aucune donnée vocale ne quitte ta machine
- 💸 **Gratuit à vie** : pas d'abonnement, pas de freemium
- 💻 **Fonctionne partout** : GPU NVIDIA détecté et utilisé automatiquement, sinon repli transparent sur le CPU
- 🌍 **Multilingue** : français, anglais, et toutes les langues supportées par Whisper
- 🎯 **Précis** : qualité state-of-the-art (le modèle Whisper d'OpenAI)
- 🪟 **Universel** : fonctionne dans n'importe quelle fenêtre Windows (navigateur, mail, IDE, jeu…)
- 🎛️ **Configurable** : raccourci, modèle, langue, matériel, son… tout est ajustable depuis l'interface
- 🪟 **Overlay discret** pendant l'enregistrement
- 📜 **Historique** des dernières transcriptions
- 🔁 **Réinjection rapide** du dernier texte (raccourci dédié)
- 🚀 **Démarrage automatique** avec Windows (optionnel)

## Deux façons de l'utiliser

### A) Version « clé en main » (.exe, sans rien installer) — recommandé

Pour utiliser l'app sans connaître Python : récupère l'archive `.zip` fournie (build autonome), puis :

1. **Décompresse** entièrement le dossier où tu veux (garde le dossier `Whisper` intact).
2. Ouvre le dossier `Whisper` et **double-clique sur `Whisper.exe`**.
   - Windows peut afficher « éditeur inconnu » → *Informations complémentaires* → *Exécuter quand même*.
3. Au **premier lancement**, l'app télécharge une seule fois le modèle (connexion Internet requise, quelques minutes). Ensuite, tout fonctionne hors-ligne.

> Le build par défaut tourne sur le **processeur (CPU)** : aucune carte graphique nécessaire.

### B) Version source (pour développer / personnaliser)

#### Prérequis

- **Windows 10/11**
- **Python 3.10 à 3.12** ([télécharger ici](https://www.python.org/downloads/)) — évite la toute dernière 3.13 pour le moment (certaines dépendances n'ont pas encore de paquet précompilé).
- Un microphone
- *(Optionnel)* un **GPU NVIDIA** avec 4+ Go de VRAM pour accélérer les gros modèles.

#### Installation

```powershell
# 1. Récupérer le code (clone Git, ou décompresse l'archive source)
git clone https://github.com/Fuydi0/whisper-home-made.git
cd whisper-home-made

# 2. Créer un environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1
#   Si PowerShell bloque le script d'activation :
#   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 3. Installer les dépendances de base (CPU, fonctionne partout)
pip install -r requirements.txt

# 4. (Optionnel) accélération GPU NVIDIA — uniquement si tu as une carte NVIDIA
pip install -r requirements-gpu.txt
```

#### Lancement

```powershell
python whisper_main.py
```

Au premier lancement, un écran d'accueil te laisse choisir ton modèle et ta langue, puis le modèle est téléchargé automatiquement dans le cache HuggingFace.

## Usage

1. Lance l'application : une icône apparaît dans le system tray (barre des tâches).
2. Appuie sur **`Ctrl+Space`** (mode *toggle* par défaut), parle, puis ré-appuie sur **`Ctrl+Space`**.
3. Le texte transcrit est tapé dans la fenêtre active.

| Touche | Action |
|---|---|
| `Ctrl+Space` | Démarre / arrête l'enregistrement (configurable) |
| `Esc` | Annule l'enregistrement en cours |
| `F9` | Réinjecte la dernière transcription |

## Configuration

Toute la configuration se trouve dans [`config.toml`](config.toml) **et** dans l'interface (clic sur l'icône → Paramètres). Sections principales :

### `[hotkey]`
- `key` : touche d'activation (`ctrl+space`, `f8`, `f9`, lettre, combo…)
- `mode` : `toggle` (appui = démarre, ré-appui = stoppe) ou `push_to_talk` (maintien)
- `cancel_key` : touche pour annuler (défaut `esc`)
- `reinject_key` : touche pour réinjecter le dernier texte (défaut `f9`)

### `[model]`
- `name` : `tiny`, `base`, `small`, `medium`, `large-v3-turbo`, `large-v3`
- `device` : `auto` (recommandé — GPU si disponible, sinon CPU), `cuda` ou `cpu`
- `compute_type` : `auto` (recommandé — déduit du matériel), ou `int8` / `float16` / `float32`
- `language` : code ISO (`fr`, `en`, `es`…) ou `auto` pour auto-détection
- `beam_size` : qualité vs vitesse (5 = bon compromis)
- `initial_prompt` : vocabulaire/contexte personnalisé (noms propres, jargon…)

### `[audio]`
- `samplerate` : 16000 Hz (recommandé pour Whisper)
- `channels` : 1 (mono)

### `[vad]`
- `enabled` : pré-rogne les silences via Silero VAD *(optionnel ; faster-whisper applique de toute façon son propre VAD)*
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
- `onboarded` : passe à `true` une fois l'écran d'accueil affiché (interne)

### `[ui]`
- `overlay_enabled` : afficher l'overlay visuel pendant l'enregistrement

## Architecture

```
whisper_main.py          # Point d'entrée (gestion crash, redirection stdio, setup CUDA)
config.toml              # Configuration utilisateur
requirements.txt         # Dépendances de base (CPU, fonctionne partout)
requirements-gpu.txt     # Accélération GPU NVIDIA (optionnel)
requirements-dev.txt     # Outils de build (PyInstaller, Pillow)
Whisper.spec             # Spec PyInstaller (build de l'exécutable)
src/
├── app.py               # Application principale (orchestration, hotkeys, cycle d'enregistrement)
├── audio.py             # Capture audio (sounddevice) + VAD optionnel
├── transcribe.py        # Transcription (faster-whisper) + détection auto du matériel
├── inject.py            # Injection texte (presse-papier / SendInput Unicode)
├── config.py            # Lecture/écriture config.toml (atomique)
├── cuda_paths.py        # Setup PATH pour les DLL CUDA bundlées
├── history.py           # Historique des transcriptions (borné)
├── logger.py            # Logging
├── autostart.py         # Démarrage automatique Windows
├── sounds.py            # Sons de feedback
├── models_catalog.py    # Catalogue des modèles Whisper disponibles
├── paths.py             # Résolution des chemins (dev / exe)
└── ui/
    ├── settings.py          # Fenêtre principale (sidebar + pages)
    ├── tray.py              # Icône system tray
    ├── overlay.py          # Overlay visuel pendant l'enregistrement
    ├── onboarding.py       # Dialogue de premier lancement
    ├── model_loader.py     # Chargement du modèle en arrière-plan (+ erreurs claires)
    ├── transcribe_worker.py # Transcription dans un thread
    ├── components.py       # Widgets réutilisables
    ├── theme.py            # Thème / couleurs
    └── pages/              # Pages des paramètres (home, modes, vocabulary,
                            #   configuration, sound, history)
scripts/                 # make_icon.py, package.ps1 (build), install_shortcut.ps1
assets/whisper.ico       # Icône application
sounds/                  # Sons de feedback (start.wav, stop.wav)
```

## Build standalone (PyInstaller)

Pour générer un `.exe` autonome qui ne nécessite pas Python installé :

```powershell
pip install -r requirements-dev.txt

# Build CPU (léger, aucun GPU requis) — recommandé pour distribuer largement
.\scripts\package.ps1

# Build GPU (embarque les DLL CUDA, ~1,2 Go)
.\scripts\package.ps1 -Gpu
```

Le script produit `dist/Whisper/Whisper.exe` ainsi qu'une archive `dist/Whisper-cpu-<date>.zip` (ou `-gpu-`) prête à être transmise, avec un `LISEZMOI.txt` d'instructions.

## Troubleshooting

**La transcription est lente**
- C'est normal sur CPU avec un gros modèle. Choisis un modèle plus petit (`small` ou `base`) dans Paramètres → Modes.
- Si tu as un GPU NVIDIA, installe `requirements-gpu.txt` et choisis « Carte graphique NVIDIA » dans Modes.

**Erreur de chargement du modèle**
- Au premier lancement, une connexion Internet est nécessaire pour télécharger le modèle.
- En cas d'erreur GPU, l'app propose automatiquement de basculer sur le CPU.

**Le micro n'est pas détecté**
- Va dans Paramètres Windows → Confidentialité → Microphone et autorise l'accès.
- Vérifie le bon périphérique dans les paramètres son Windows (et teste-le dans Paramètres → Sound).

**Le texte ne s'injecte pas**
- Certaines applications (jeux plein écran, apps avec antitriche) bloquent l'injection.
- Essaie de basculer `inject.method` entre `clipboard` et `unicode`.

**Le hotkey ne répond pas**
- Une autre app utilise peut-être déjà ce raccourci ; change la touche dans Paramètres → Configuration.

**Logs et crash reports**
- Tu trouveras les logs dans `%USERPROFILE%\.whisper-home-made\` (`app.log`, `stdio.log`, `crash.log`).

## Contribuer

Les contributions sont les bienvenues ! N'hésite pas à ouvrir une [issue](https://github.com/Fuydi0/whisper-home-made/issues) pour signaler un bug ou proposer une fonctionnalité, ou à soumettre une [pull request](https://github.com/Fuydi0/whisper-home-made/pulls).

## Licence

[MIT](LICENSE) — Timo Cacheux, 2026.

Tu peux utiliser, modifier, redistribuer ce projet librement, y compris à des fins commerciales. Aucune obligation, juste créditer l'auteur original.

## Crédits

Construit avec :
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — moteur Whisper accéléré
- [Silero VAD](https://github.com/snakers4/silero-vad) — détection d'activité vocale (optionnelle)
- [PySide6](https://wiki.qt.io/Qt_for_Python) — interface graphique
- [sounddevice](https://python-sounddevice.readthedocs.io/) — capture audio
- [pynput](https://pynput.readthedocs.io/) — gestion du clavier global

Et bien sûr, [Whisper d'OpenAI](https://github.com/openai/whisper) qui rend tout ça possible.

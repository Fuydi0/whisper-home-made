# Contribuer à Whisper Home Made

Merci de ton intérêt ! Les contributions sont les bienvenues.

## Signaler un bug ou proposer une idée

Ouvre une [issue](https://github.com/Fuydi0/whisper-home-made/issues) en décrivant :
- ce que tu faisais et ce qui s'est passé ;
- ce que tu attendais ;
- ta config (Windows, GPU NVIDIA ou non, modèle utilisé) ;
- les logs si possible (`%USERPROFILE%\.whisper-home-made\app.log` et `crash.log`).

## Développer

```powershell
git clone https://github.com/Fuydi0/whisper-home-made.git
cd whisper-home-made
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# (optionnel) accélération GPU : pip install -r requirements-gpu.txt
python whisper_main.py
```

Avant d'ouvrir une pull request :
- vérifie que tout compile : `python -m compileall src whisper_main.py` ;
- garde le principe directeur du projet : **ça doit marcher partout, même sans GPU NVIDIA** (ne jamais réintroduire un défaut GPU-only) ;
- respecte le style existant (commentaires concis, français pour l'UI).

## Construire l'exécutable

```powershell
pip install -r requirements-dev.txt
.\scripts\package.ps1        # build CPU (léger)
.\scripts\package.ps1 -Gpu   # build GPU (embarque les DLL CUDA)
```

## Licence

En contribuant, tu acceptes que ton code soit distribué sous licence [MIT](LICENSE).

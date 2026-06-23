import os
from pathlib import Path
import sys

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

from src.paths import app_dir, user_data_dir, bundle_dir

# Config is read-write: we write changes from the UI. We must use a writable
# location. In frozen mode, we keep config alongside the .exe (app_dir is
# writable when installed in a per-user folder), with a fallback to user_data.
def _resolve_config_path() -> Path:
    candidate = app_dir() / "config.toml"
    if candidate.exists():
        return candidate
    user_candidate = user_data_dir() / "config.toml"
    if user_candidate.exists():
        return user_candidate
    # First run: copy the bundled default to user_data if frozen
    bundled = bundle_dir() / "config.toml"
    if bundled.exists() and bundled != candidate:
        try:
            # utf-8-sig retire un éventuel BOM pour écrire une copie propre.
            user_candidate.write_text(bundled.read_text(encoding="utf-8-sig"),
                                      encoding="utf-8")
            return user_candidate
        except Exception:
            pass
    return candidate

CONFIG_PATH = _resolve_config_path()
ROOT = app_dir()  # backwards-compat


def _load_toml(path: Path) -> dict:
    # Lecture tolérante au BOM : certains éditeurs (Notepad) et PowerShell
    # ajoutent un BOM UTF-8 en tête de fichier, que tomllib.load() (qui attend
    # de l'UTF-8 strict) refuse. utf-8-sig retire le BOM s'il est présent.
    text = path.read_text(encoding="utf-8-sig")
    return tomllib.loads(text)


def load(path: Path | None = None) -> dict:
    path = path or CONFIG_PATH
    try:
        return _load_toml(path)
    except (OSError, tomllib.TOMLDecodeError):
        # Config absente ou corrompue : on retombe sur le défaut bundlé pour ne
        # jamais empêcher l'app de démarrer.
        bundled = bundle_dir() / "config.toml"
        if bundled.exists() and bundled != path:
            return _load_toml(bundled)
        raise


def save(cfg: dict, path: Path | None = None):
    path = path or CONFIG_PATH
    # Écriture atomique : on écrit dans un fichier temporaire puis on remplace,
    # pour éviter de corrompre la config si l'écriture est interrompue.
    tmp = Path(str(path) + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for section, values in cfg.items():
            if not isinstance(values, dict):
                continue
            f.write(f"[{section}]\n")
            for k, v in values.items():
                f.write(f"{k} = {_fmt(v)}\n")
            f.write("\n")
    os.replace(tmp, path)


def _fmt(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return '"' + v.replace('"', '\\"') + '"'
    return str(v)

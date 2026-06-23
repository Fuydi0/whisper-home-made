import json
import os
import time
from pathlib import Path

from src.paths import user_data_dir

HISTORY_DIR = user_data_dir()
HISTORY_FILE = HISTORY_DIR / "history.jsonl"

# Garde-fou absolu pour éviter que le fichier grossisse sans fin, même si un
# appelant passe un max_entries déraisonnable.
_HARD_CAP = 1000


def append(text: str, model: str, duration_s: float, transcribe_s: float,
           max_entries: int = 50):
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": time.time(),
        "text": text,
        "model": model,
        "duration_s": round(duration_s, 2),
        "transcribe_s": round(transcribe_s, 2),
    }

    keep = max(1, min(int(max_entries), _HARD_CAP))
    existing: list[str] = []
    if HISTORY_FILE.exists():
        try:
            existing = HISTORY_FILE.read_text(encoding="utf-8").splitlines()
        except Exception:
            existing = []
    existing.append(json.dumps(entry, ensure_ascii=False))
    # On ne conserve que les `keep` dernières entrées.
    existing = [ln for ln in existing if ln.strip()][-keep:]

    # Écriture atomique : on écrit dans un fichier temporaire puis on remplace,
    # pour ne jamais laisser un fichier d'historique tronqué/corrompu.
    tmp = HISTORY_FILE.with_suffix(".jsonl.tmp")
    try:
        tmp.write_text("\n".join(existing) + "\n", encoding="utf-8")
        os.replace(tmp, HISTORY_FILE)
    except Exception:
        # En dernier recours, append simple (mieux que perdre l'entrée).
        try:
            with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass


def read(limit: int = 50) -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    lines = HISTORY_FILE.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines[-limit:]:
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return list(reversed(out))


def clear():
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()

import json
import time
from pathlib import Path

from src.paths import user_data_dir

HISTORY_DIR = user_data_dir()
HISTORY_FILE = HISTORY_DIR / "history.jsonl"


def append(text: str, model: str, duration_s: float, transcribe_s: float):
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": time.time(),
        "text": text,
        "model": model,
        "duration_s": round(duration_s, 2),
        "transcribe_s": round(transcribe_s, 2),
    }
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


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

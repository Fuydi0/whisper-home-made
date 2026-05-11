"""Diagnostic entry: import each layer one at a time, print after each step."""
import sys, os, traceback
from pathlib import Path

LOG = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".whisper-home-made" / "diag.log"
LOG.parent.mkdir(parents=True, exist_ok=True)

def step(name, fn):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"BEGIN {name}\n")
            f.flush()
        fn()
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"OK    {name}\n")
            f.flush()
    except BaseException as e:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"FAIL  {name}: {type(e).__name__}: {e}\n")
            traceback.print_exc(file=f)
            f.flush()
        raise

if __name__ == "__main__":
    LOG.write_text(f"=== diag start ===\nfrozen={getattr(sys,'frozen',False)}\nexe={sys.executable}\n", encoding="utf-8")
    step("import src.paths", lambda: __import__("src.paths"))
    step("import src.cuda_paths", lambda: __import__("src.cuda_paths"))
    step("import numpy", lambda: __import__("numpy"))
    step("import sounddevice", lambda: __import__("sounddevice"))
    step("import pynput", lambda: __import__("pynput"))
    step("import pynput.keyboard", lambda: __import__("pynput.keyboard"))
    step("import pyperclip", lambda: __import__("pyperclip"))
    step("import PySide6.QtWidgets", lambda: __import__("PySide6.QtWidgets"))
    step("import ctranslate2", lambda: __import__("ctranslate2"))
    step("import faster_whisper", lambda: __import__("faster_whisper"))
    step("import silero_vad", lambda: __import__("silero_vad"))
    step("import torch", lambda: __import__("torch"))
    step("from faster_whisper import WhisperModel", lambda: __import__("faster_whisper").WhisperModel)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("=== all imports OK ===\n")

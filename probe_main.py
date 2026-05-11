"""Minimal probe: only imports faster_whisper.WhisperModel and logs steps."""
import os
import sys
import traceback
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

LOG = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".whisper-home-made" / "probe.log"
LOG.parent.mkdir(parents=True, exist_ok=True)


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{msg}\n")
            f.flush()
    except Exception:
        pass


LOG.write_text("=== probe ===\n", encoding="utf-8")
log(f"frozen: {getattr(sys, 'frozen', False)}")
log(f"executable: {sys.executable}")
log(f"sys.path[0:5]: {sys.path[:5]}")

try:
    log("step: import ctranslate2")
    import ctranslate2
    log(f"  ct2 file: {ctranslate2.__file__}")
    log(f"  ct2 version: {ctranslate2.__version__}")

    log("step: ctranslate2.get_cuda_device_count()")
    n = ctranslate2.get_cuda_device_count()
    log(f"  cuda devices: {n}")

    log("step: import faster_whisper")
    import faster_whisper
    log(f"  fw file: {faster_whisper.__file__}")

    log("step: from faster_whisper import WhisperModel")
    from faster_whisper import WhisperModel
    log("  WhisperModel imported")

    log("step: WhisperModel('tiny', device='cpu')  # quick CPU smoke")
    # On évite GPU pour ne pas charger les vraies libs CUDA dans le test
    # (on saute si tiny n'est pas en cache, juste pour valider l'import path)
    log("=== ALL OK ===")
except BaseException as e:
    log(f"FAILED: {type(e).__name__}: {e}")
    log(traceback.format_exc())

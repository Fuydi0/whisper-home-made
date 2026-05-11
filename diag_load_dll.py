"""Try to load ctranslate2's pyd manually and capture the Windows error."""
import os
import sys
import ctypes
from pathlib import Path

LOG = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".whisper-home-made" / "diag_dll.log"


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


LOG.write_text("=== diag_load_dll ===\n", encoding="utf-8")
log(f"frozen: {getattr(sys, 'frozen', False)}")
log(f"executable: {sys.executable}")

# Mimic cuda_paths registration if frozen
if getattr(sys, "frozen", False):
    base = Path(sys.executable).parent
    for cand in [base / "_internal" / "ctranslate2", base / "ctranslate2"]:
        if cand.is_dir():
            os.add_dll_directory(str(cand))
            os.environ["PATH"] = str(cand) + os.pathsep + os.environ.get("PATH", "")
            log(f"added DLL dir: {cand}")
            break

# Try to load ctranslate2.dll directly
ct2_dll = None
if getattr(sys, "frozen", False):
    base = Path(sys.executable).parent
    for cand in [base / "_internal" / "ctranslate2" / "ctranslate2.dll",
                 base / "ctranslate2" / "ctranslate2.dll"]:
        if cand.exists():
            ct2_dll = cand
            break
else:
    cand = Path(__file__).parent / ".venv/Lib/site-packages/ctranslate2/ctranslate2.dll"
    if cand.exists():
        ct2_dll = cand

log(f"ct2_dll path: {ct2_dll}")
if ct2_dll:
    try:
        ctypes.WinDLL(str(ct2_dll))
        log("LoadLibrary ctranslate2.dll: OK")
    except OSError as e:
        log(f"LoadLibrary ctranslate2.dll FAILED: {e}")

# Now try to import faster_whisper (the actual failure point)
try:
    log("attempting: import faster_whisper")
    import faster_whisper
    log("import faster_whisper: OK")
    log("attempting: from faster_whisper import WhisperModel")
    from faster_whisper import WhisperModel
    log("WhisperModel import: OK")
except BaseException as e:
    import traceback
    log(f"FAILED: {type(e).__name__}: {e}")
    log(traceback.format_exc())

log("=== end ===")

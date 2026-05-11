"""Entry point for Whisper Home Made.

Adds:
- faulthandler to catch native segfaults
- redirected stdout/stderr to a log file (so we never lose output even when
  console is hidden)
- Qt message handler that forwards qDebug/qWarning/qCritical to our log
"""

import os
import sys
import traceback
import faulthandler
from pathlib import Path
from datetime import datetime

# OpenMP conflict workaround: torch and ctranslate2 both bundle libiomp5md.dll.
# Without this flag, loading both triggers STATUS_STACK_BUFFER_OVERRUN (0xC0000409)
# during `from faster_whisper import WhisperModel`. This tells OpenMP to tolerate
# the duplicate, which is safe in practice for our sequential use case.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")


USER = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".whisper-home-made"
USER.mkdir(parents=True, exist_ok=True)
CRASH = USER / "crash.log"
STDIO = USER / "stdio.log"


def _record(msg: str):
    try:
        with open(CRASH, "a", encoding="utf-8") as f:
            f.write(msg)
            f.flush()
    except Exception:
        pass


def _record_exc(exc_type, exc_value, exc_tb):
    _record(f"\n=== {datetime.now()} EXCEPTION ===\n"
            f"frozen: {getattr(sys, 'frozen', False)}\n"
            f"executable: {sys.executable}\n")
    try:
        with open(CRASH, "a", encoding="utf-8") as f:
            traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
            f.flush()
    except Exception:
        pass


def _redirect_stdio():
    # Redirect stdout/stderr to a file so we capture native warnings/errors
    # even when there is no console attached.
    try:
        f = open(STDIO, "a", encoding="utf-8", buffering=1)
        sys.stdout = f
        sys.stderr = f
        print(f"\n=== {datetime.now()} stdio attached ===", flush=True)
    except Exception:
        pass


def _setup_faulthandler():
    try:
        faulthandler.enable(file=open(CRASH, "a", encoding="utf-8"), all_threads=True)
    except Exception:
        pass


def _qt_message_handler(mode, ctx, msg):
    try:
        with open(STDIO, "a", encoding="utf-8") as f:
            f.write(f"[Qt {mode}] {msg}\n")
    except Exception:
        pass


def _step(name: str):
    try:
        with open(STDIO, "a", encoding="utf-8") as f:
            f.write(f"[step] {name}\n")
            f.flush()
    except Exception:
        pass


def _boot():
    _redirect_stdio()
    _setup_faulthandler()
    sys.excepthook = _record_exc

    _step("before cuda_paths import")
    import src.cuda_paths  # noqa: F401
    _step("after cuda_paths import")

    try:
        from PySide6.QtCore import qInstallMessageHandler
        qInstallMessageHandler(_qt_message_handler)
        _step("Qt message handler installed")
    except Exception as e:
        _step(f"Qt handler install failed: {e}")

    _step("before src.app import")
    from src.app import main
    _step("after src.app import; calling main()")
    main()
    _step("main() returned")


if __name__ == "__main__":
    try:
        _boot()
    except SystemExit:
        raise
    except BaseException:
        _record_exc(*sys.exc_info())
        raise

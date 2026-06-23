import os
import sys
from pathlib import Path

from src.paths import app_dir, is_frozen

APP_NAME = "WhisperHomeMade"
ROOT = app_dir()


def _startup_dir() -> Path:
    return Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def _vbs_path() -> Path:
    return _startup_dir() / f"{APP_NAME}.vbs"


def is_enabled() -> bool:
    return _vbs_path().exists()


def enable():
    if is_frozen():
        # Mode bundlé : on lance directement le .exe
        exe = Path(sys.executable)
        script = (
            f'Set WshShell = CreateObject("WScript.Shell")\r\n'
            f'WshShell.CurrentDirectory = "{exe.parent}"\r\n'
            f'WshShell.Run """{exe}""", 0, False\r\n'
        )
    else:
        # Dev : on lance via pythonw + module
        pythonw = Path(sys.executable).with_name("pythonw.exe")
        if not pythonw.exists():
            pythonw = Path(sys.executable)
        venv_pythonw = ROOT / ".venv" / "Scripts" / "pythonw.exe"
        if venv_pythonw.exists():
            pythonw = venv_pythonw
        # On lance le vrai point d'entrée whisper_main.py (et non `-m src.app`)
        # pour bénéficier du correctif OpenMP et du setup des DLL CUDA.
        entry = ROOT / "whisper_main.py"
        script = (
            f'Set WshShell = CreateObject("WScript.Shell")\r\n'
            f'WshShell.CurrentDirectory = "{ROOT}"\r\n'
            f'WshShell.Run """{pythonw}"" ""{entry}""", 0, False\r\n'
        )
    _startup_dir().mkdir(parents=True, exist_ok=True)
    _vbs_path().write_text(script, encoding="utf-8")


def disable():
    p = _vbs_path()
    if p.exists():
        p.unlink()

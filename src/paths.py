"""Path resolution that works both in dev (running from source) and when
bundled with PyInstaller.

When frozen by PyInstaller:
- sys.frozen is True
- sys._MEIPASS points to the temp extraction dir (data files)
- sys.executable points to the .exe inside dist/Whisper/

We separate three concepts:
- APP_DIR: directory containing the running .exe (or src/ in dev). Where
  config.toml, sounds/, etc. live for read/write.
- BUNDLE_DIR: directory containing bundled data (PyInstaller resources).
  Same as APP_DIR in dev, but _MEIPASS in frozen mode.
- USER_DATA_DIR: a per-user writable dir (~/.whisper-home-made) for logs,
  history, history caches.
"""

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def app_dir() -> Path:
    """Where the .exe lives (or project root in dev). Writable."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    # Dev: this file is src/paths.py → parent.parent = project root
    return Path(__file__).resolve().parent.parent


def bundle_dir() -> Path:
    """Where bundled read-only resources are. In dev = same as app_dir."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return app_dir()


def user_data_dir() -> Path:
    p = Path.home() / ".whisper-home-made"
    p.mkdir(parents=True, exist_ok=True)
    return p


def site_packages_dir() -> Path | None:
    """Try to locate site-packages where bundled NVIDIA DLLs live.
    Returns None if not found.
    """
    if is_frozen():
        # PyInstaller flattens nvidia/* into _internal/nvidia/* (or _MEIPASS/nvidia/*)
        candidates = [
            bundle_dir() / "_internal",
            bundle_dir(),
        ]
        for c in candidates:
            if (c / "nvidia").is_dir():
                return c
        return None
    # Dev
    cand = app_dir() / ".venv" / "Lib" / "site-packages"
    if cand.exists():
        return cand
    import sysconfig
    return Path(sysconfig.get_paths()["purelib"])

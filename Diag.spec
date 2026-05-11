# Diag spec: minimal exe to isolate which import crashes in frozen mode.
from pathlib import Path
import os

ROOT = Path(os.getcwd())
SP = ROOT / ".venv" / "Lib" / "site-packages"

datas = [
    (str(ROOT / "config.toml"), "."),
]
silero_data = SP / "silero_vad" / "data"
if silero_data.exists():
    for f in silero_data.iterdir():
        if f.is_file():
            datas.append((str(f), "silero_vad/data"))
fw_assets = SP / "faster_whisper" / "assets"
if fw_assets.exists():
    for f in fw_assets.iterdir():
        if f.is_file():
            datas.append((str(f), "faster_whisper/assets"))

binaries = []
for sub in ("cublas/bin", "cudnn/bin", "cuda_nvrtc/bin", "cuda_runtime/bin"):
    p = SP / "nvidia" / sub
    if p.exists():
        for dll in p.glob("*.dll"):
            binaries.append((str(dll), f"nvidia/{sub}"))

hiddenimports = [
    "src.cuda_paths", "ctranslate2", "silero_vad", "silero_vad.utils_vad",
    "faster_whisper", "tokenizers", "huggingface_hub",
    "sounddevice", "_sounddevice_data",
    "pynput.keyboard._win32", "pynput.mouse._win32",
    "pyperclip", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets",
]

a = Analysis(
    ["diag_main.py"],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "PyQt5", "PyQt6", "test", "unittest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="WhisperDiag",
    debug=False, strip=False, upx=False, console=True,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="WhisperDiag")

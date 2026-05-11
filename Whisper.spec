# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Whisper Home Made.

Build with:
    .venv\Scripts\pyinstaller.exe Whisper.spec --noconfirm

Outputs:
    dist/Whisper/Whisper.exe   (+ accompanying _internal/ folder, ~1.2 GB)

Notes:
- mode=onedir (not onefile) -> faster startup, less AV false positives.
- noupx -> avoids common heuristic flags.
- console=False -> uses pythonw, no terminal flash.
- Bundles NVIDIA cuBLAS/cuDNN DLLs from site-packages.
- Bundles silero-vad and faster-whisper data files.
"""

from pathlib import Path
import os, sys, glob

ROOT = Path(os.getcwd())
SP = ROOT / ".venv" / "Lib" / "site-packages"


# --- Data files (config, sounds, assets, models metadata) ---
datas = [
    (str(ROOT / "config.toml"), "."),
    (str(ROOT / "assets" / "whisper.ico"), "assets"),
]

# Sounds: pre-generate them so they're embedded
sounds_dir = ROOT / "sounds"
if sounds_dir.exists():
    for wav in sounds_dir.glob("*.wav"):
        datas.append((str(wav), "sounds"))

# silero-vad: ship the .jit / .onnx weights
silero_data = SP / "silero_vad" / "data"
if silero_data.exists():
    for f in silero_data.iterdir():
        if f.is_file():
            datas.append((str(f), "silero_vad/data"))

# faster-whisper: bundle its assets directory (vad model, etc.)
fw_assets = SP / "faster_whisper" / "assets"
if fw_assets.exists():
    for f in fw_assets.iterdir():
        if f.is_file():
            datas.append((str(f), "faster_whisper/assets"))


# --- Binaries (NVIDIA CUDA DLLs) ---
# We copy the cuDNN/cuBLAS DLLs DIRECTLY next to ctranslate2.dll because
# ctranslate2 looks for them in its own folder first (it ships cudnn64_9.dll
# alongside its own DLL). Loading two copies from different paths triggers
# STATUS_STACK_BUFFER_OVERRUN at startup.
binaries = []
ctranslate2_target = "ctranslate2"
for sub in ("cublas/bin", "cudnn/bin", "cuda_nvrtc/bin", "cuda_runtime/bin"):
    p = SP / "nvidia" / sub
    if p.exists():
        for dll in p.glob("*.dll"):
            binaries.append((str(dll), ctranslate2_target))


# --- Hidden imports (stuff PyInstaller can miss) ---
hiddenimports = [
    "src.cuda_paths",
    "ctranslate2",
    "silero_vad",
    "silero_vad.utils_vad",
    "faster_whisper",
    "tokenizers",
    "huggingface_hub",
    "sounddevice",
    "_sounddevice_data",
    "pynput.keyboard._win32",
    "pynput.mouse._win32",
    "pyperclip",
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
]


a = Analysis(
    ["whisper_main.py"],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    module_collection_mode={
        # Don't auto-collect nvidia/* — we copy what we need into ctranslate2/
        "nvidia": "py",
    },
    excludes=[
        "tkinter",
        "matplotlib",
        "scipy",
        "pandas",
        "PyQt5",
        "PyQt6",
        "test",
        "unittest",
        # torch / silero_vad cause OpenMP DLL conflicts with ctranslate2.
        # We accept the trade-off: VAD is disabled in frozen builds; users
        # can still adjust silence threshold via faster-whisper's own VAD.
        "torch",
        "torchgen",
        "torchaudio",
        "silero_vad",
        "transformers",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Whisper",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,             # important: avoid AV false positives
    console=False,         # GUI app, no terminal (faulthandler still logs to file)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "assets" / "whisper.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Whisper",
)

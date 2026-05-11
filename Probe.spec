# Minimal probe spec to repro the crash with bare imports.
from pathlib import Path
import os

ROOT = Path(os.getcwd())
SP = ROOT / ".venv" / "Lib" / "site-packages"

datas = []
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
            binaries.append((str(dll), "ctranslate2"))

a = Analysis(
    ["probe_main.py"],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=["ctranslate2", "faster_whisper", "tokenizers", "huggingface_hub"],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "PyQt5", "PyQt6", "test", "unittest",
              "torch", "torchaudio", "silero_vad", "PySide6", "sounddevice", "pynput", "pyperclip"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Probe",
          debug=False, strip=False, upx=False, console=True)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="Probe")

import os
import sys
from pathlib import Path

from src.paths import site_packages_dir, is_frozen


def register():
    if sys.platform != "win32":
        return
    if is_frozen():
        # In frozen builds, all DLLs (ctranslate2.dll + cuDNN + cuBLAS) are
        # bundled in _internal/ctranslate2/. We add this directory to the DLL
        # search path so the loader finds them before any other CUDA install.
        from src.paths import bundle_dir
        ct2_dir = bundle_dir() / "_internal" / "ctranslate2"
        if not ct2_dir.is_dir():
            ct2_dir = bundle_dir() / "ctranslate2"
        if ct2_dir.is_dir():
            try:
                os.add_dll_directory(str(ct2_dir))
            except (OSError, AttributeError):
                pass
            os.environ["PATH"] = str(ct2_dir) + os.pathsep + os.environ.get("PATH", "")
        return
    sp = site_packages_dir()
    if sp is None:
        return
    candidates = [
        sp / "nvidia" / "cublas" / "bin",
        sp / "nvidia" / "cudnn" / "bin",
        sp / "nvidia" / "cuda_nvrtc" / "bin",
        sp / "nvidia" / "cuda_runtime" / "bin",
    ]
    for p in candidates:
        if p.is_dir():
            try:
                os.add_dll_directory(str(p))
            except (OSError, AttributeError):
                pass
            os.environ["PATH"] = str(p) + os.pathsep + os.environ.get("PATH", "")


register()

import shutil
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from src.transcribe import Transcriber
from src.models_catalog import by_id


def _friendly_error(e: Exception) -> str:
    """Turn a raw faster-whisper/HuggingFace exception into a message a
    non-technical user can act on."""
    s = str(e)
    low = s.lower()
    net = ("connection", "getaddrinfo", "timed out", "timeout", "network",
           "temporarily", "resolve", "ssl", "max retries", "connexion",
           "failed to establish")
    if any(k in low for k in net):
        return ("Téléchargement du modèle impossible — vérifie ta connexion "
                "Internet (le modèle se télécharge une seule fois au premier "
                "lancement), puis réessaie.")
    if "space" in low or "espace" in low or "disk full" in low:
        return "Espace disque insuffisant pour télécharger le modèle."
    if any(k in low for k in ("cuda", "cudnn", "cublas")):
        return ("Problème avec le GPU NVIDIA. L'app bascule normalement sur le "
                "processeur ; choisis « Processeur (CPU) » dans Modes si le "
                "souci persiste.\n\nDétail : " + s)
    return s


class ModelLoaderThread(QThread):
    progress = Signal(str)
    finished_ok = Signal(object)
    failed = Signal(str)

    def __init__(self, name: str, device: str, compute_type: str,
                 language: str, beam_size: int, initial_prompt: str = "",
                 warmup: bool = True):
        super().__init__()
        self.name = name
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.beam_size = beam_size
        self.initial_prompt = initial_prompt
        self.warmup = warmup

    def _check_disk_space(self) -> str | None:
        """Return an error message if there is clearly not enough free disk
        space for the model download, else None."""
        m = by_id(self.name)
        if not m:
            return None
        needed = int(m["size_mb"] * 1.5)  # download + extraction margin, in MB
        try:
            free_mb = shutil.disk_usage(Path.home()).free / (1024 * 1024)
        except Exception:
            return None
        if free_mb < needed:
            return (f"Espace disque insuffisant : il faut ~{needed} Mo libres "
                    f"pour le modèle {self.name} (disponible : "
                    f"{int(free_mb)} Mo).")
        return None

    def run(self):
        try:
            disk_err = self._check_disk_space()
            if disk_err:
                self.failed.emit(disk_err)
                return
            self.progress.emit(f"Téléchargement / chargement de {self.name}…")
            t = Transcriber(self.name, self.device, self.compute_type,
                            self.language, self.beam_size, self.initial_prompt)
            t.load()
            if t.fell_back:
                self.progress.emit("GPU indisponible — bascule automatique sur le processeur (CPU)")
            if self.warmup:
                where = "GPU" if t.device == "cuda" else "CPU"
                self.progress.emit(f"Préchauffage du modèle ({where})…")
                t.warmup()
            self.finished_ok.emit(t)
        except Exception as e:
            self.failed.emit(_friendly_error(e))

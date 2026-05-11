from PySide6.QtCore import QThread, Signal

from src.transcribe import Transcriber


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

    def run(self):
        try:
            self.progress.emit(f"Téléchargement / chargement {self.name}…")
            t = Transcriber(self.name, self.device, self.compute_type,
                            self.language, self.beam_size, self.initial_prompt)
            t.load()
            if self.warmup:
                self.progress.emit("Warmup GPU…")
                t.warmup()
            self.finished_ok.emit(t)
        except Exception as e:
            self.failed.emit(str(e))

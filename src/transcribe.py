from src import cuda_paths  # noqa: F401  (must import before faster_whisper)
from src.diag_step import step as _s

_s("transcribe: before threading/numpy")
import threading
import numpy as np
_s("transcribe: before from faster_whisper import WhisperModel")
from faster_whisper import WhisperModel
_s("transcribe: after from faster_whisper import WhisperModel")

from src.logger import get

log = get()


class Transcriber:
    def __init__(self, name: str, device: str, compute_type: str,
                 language: str, beam_size: int, initial_prompt: str = ""):
        self.name = name
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.beam_size = beam_size
        self.initial_prompt = initial_prompt or ""
        self.model: WhisperModel | None = None
        self._lock = threading.Lock()

    def load(self):
        log.info(f"chargement modèle {self.name} ({self.device}/{self.compute_type})…")
        self.model = WhisperModel(self.name, device=self.device, compute_type=self.compute_type)
        log.info("modèle prêt")

    def unload(self):
        with self._lock:
            self.model = None
        import gc
        gc.collect()

    def transcribe(self, audio: np.ndarray) -> str:
        if self.model is None:
            return ""
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        with self._lock:
            segments, _ = self.model.transcribe(
                audio,
                language=self.language if self.language != "auto" else None,
                beam_size=self.beam_size,
                vad_filter=True,  # use faster-whisper's onnx VAD (no torch dep)
                initial_prompt=self.initial_prompt or None,
            )
            return "".join(s.text for s in segments).strip()

    def transcribe_streaming(self, audio: np.ndarray, on_segment):
        """Transcribe and yield text progressively via callback.

        on_segment(accumulated_text: str) is called after each segment.
        Returns the final concatenated text.
        """
        if self.model is None:
            return ""
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        accumulated = ""
        with self._lock:
            segments, _ = self.model.transcribe(
                audio,
                language=self.language if self.language != "auto" else None,
                beam_size=self.beam_size,
                vad_filter=True,  # use faster-whisper's onnx VAD (no torch dep)
                initial_prompt=self.initial_prompt or None,
            )
            for seg in segments:
                accumulated += seg.text
                try:
                    on_segment(accumulated.strip())
                except Exception:
                    pass
        return accumulated.strip()

    def warmup(self):
        if self.model is None:
            return
        silence = np.zeros(16000, dtype=np.float32)
        self.transcribe(silence)
        log.info("warmup OK")

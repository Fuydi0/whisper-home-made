from src import cuda_paths  # noqa: F401  (must import before faster_whisper)

import threading
import numpy as np
from faster_whisper import WhisperModel

from src.logger import get

log = get()


def resolve_device(device: str, compute_type: str) -> tuple[str, str]:
    """Resolve the requested (device, compute_type) to values that actually
    work on THIS machine.

    - device="auto"  -> "cuda" if an NVIDIA GPU is available, else "cpu".
    - device="cuda"  -> silently downgrades to "cpu" when no GPU is present
      (so the app never dead-ends on a machine without an NVIDIA card).
    - device="cpu"   -> stays on CPU.

    compute_type is validated against what ctranslate2 actually supports for
    the effective device. "auto"/"default" (or an unsupported value) becomes a
    sane default: int8 on CPU, float16 on GPU.
    """
    import ctranslate2

    want_dev = (device or "auto").strip().lower()
    want_ct = (compute_type or "auto").strip().lower()

    # On ne sonde CUDA que si l'utilisateur veut GPU/auto. Quand device="cpu"
    # est explicite, on évite la sonde (inutile, et potentiellement lente sur un
    # build CPU sans runtime CUDA).
    if want_dev == "cpu":
        eff_dev = "cpu"
    else:
        try:
            cuda_ok = ctranslate2.get_cuda_device_count() > 0
        except Exception:
            cuda_ok = False
        eff_dev = "cuda" if cuda_ok else "cpu"

    try:
        supported = set(ctranslate2.get_supported_compute_types(eff_dev))
    except Exception:
        supported = set()

    if want_ct in ("auto", "default") or (supported and want_ct not in supported):
        if eff_dev == "cuda":
            eff_ct = ("float16" if "float16" in supported
                      else "int8_float16" if "int8_float16" in supported
                      else "default")
        else:
            eff_ct = "int8" if (not supported or "int8" in supported) else "default"
    else:
        eff_ct = want_ct

    return eff_dev, eff_ct


class Transcriber:
    def __init__(self, name: str, device: str, compute_type: str,
                 language: str, beam_size: int, initial_prompt: str = ""):
        self.name = name
        # Requested values (from config) vs. the ones we actually loaded with.
        self.requested_device = device
        self.requested_compute_type = compute_type
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.beam_size = beam_size
        self.initial_prompt = initial_prompt or ""
        self.model: WhisperModel | None = None
        self.fell_back = False  # True if we had to downgrade GPU -> CPU
        self._lock = threading.Lock()

    def load(self):
        eff_dev, eff_ct = resolve_device(self.requested_device,
                                         self.requested_compute_type)
        try:
            log.info(f"chargement modèle {self.name} ({eff_dev}/{eff_ct})…")
            self.model = WhisperModel(self.name, device=eff_dev,
                                      compute_type=eff_ct)
            self.device, self.compute_type = eff_dev, eff_ct
        except Exception as e:
            # A GPU load can still fail with a present-but-broken CUDA stack
            # (missing/incompatible drivers or cuDNN). Retry on CPU so the app
            # stays usable instead of dead-ending.
            if eff_dev == "cuda":
                log.warning(f"échec du chargement GPU ({e}); bascule sur CPU/int8")
                self.model = WhisperModel(self.name, device="cpu",
                                          compute_type="int8")
                self.device, self.compute_type = "cpu", "int8"
                self.fell_back = True
            else:
                raise
        log.info(f"modèle prêt ({self.device}/{self.compute_type})")

    def unload(self):
        with self._lock:
            model, self.model = self.model, None
        # On supprime explicitement la référence avant le GC pour aider la
        # libération de la mémoire native (CTranslate2 / VRAM).
        del model
        import gc
        gc.collect()

    def transcribe(self, audio: np.ndarray) -> str:
        if self.model is None:
            log.warning("transcribe() appelé alors qu'aucun modèle n'est chargé")
            return ""
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        with self._lock:
            if self.model is None:
                return ""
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
            log.warning("transcribe_streaming() appelé sans modèle chargé")
            return ""
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        accumulated = ""
        with self._lock:
            if self.model is None:
                return ""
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

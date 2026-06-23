import queue
import threading
import numpy as np
import sounddevice as sd

from src.logger import get

log = get()


class Recorder:
    def __init__(self, samplerate: int = 16000, channels: int = 1):
        self.samplerate = samplerate
        self.channels = channels
        self._q: queue.Queue = queue.Queue()
        self._stream: sd.InputStream | None = None
        self._level_lock = threading.Lock()
        self._last_level: float = 0.0  # RMS du dernier chunk, dans [0, 1]

    def _callback(self, indata, frames, time_info, status):
        if status:
            log.debug(f"audio status: {status}")
        chunk = indata.copy()
        self._q.put(chunk)
        # Calcule un niveau RMS pour le visuel — sans toucher à la queue
        try:
            rms = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
            with self._level_lock:
                self._last_level = min(1.0, rms * 6.0)
        except Exception:
            pass

    def start(self):
        self._q = queue.Queue()
        with self._level_lock:
            self._last_level = 0.0
        self._stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=self.channels,
            dtype="float32",
            blocksize=512,
            callback=self._callback,
        )
        self._stream.start()

    def stop(self) -> np.ndarray:
        if self._stream is None:
            return np.zeros(0, dtype=np.float32)
        self._stream.stop()
        self._stream.close()
        self._stream = None
        chunks = []
        while not self._q.empty():
            chunks.append(self._q.get_nowait())
        if not chunks:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(chunks, axis=0).flatten().astype(np.float32)

    def current_level(self) -> float:
        with self._level_lock:
            return self._last_level


def trim_with_vad(audio: np.ndarray, samplerate: int, threshold: float,
                  min_silence_ms: int) -> np.ndarray:
    if audio.size == 0:
        return audio
    # silero VAD n'accepte que 8000 / 16000 Hz (ou un multiple de 16000). Pour
    # tout autre taux, on saute le pré-rognage : faster-whisper applique de toute
    # façon son propre VAD interne (vad_filter=True).
    if samplerate not in (8000, 16000) and samplerate % 16000 != 0:
        return audio
    try:
        from silero_vad import get_speech_timestamps
        import torch
    except ImportError:
        return audio
    try:
        model = _vad_model()
        tensor = torch.from_numpy(audio)
        ts = get_speech_timestamps(
            tensor, model,
            sampling_rate=samplerate,
            threshold=threshold,
            min_silence_duration_ms=min_silence_ms,
        )
    except Exception:
        # En cas de pépin (taux inattendu, modèle indisponible…), on ne casse
        # jamais la dictée : on renvoie l'audio non modifié.
        log.exception("VAD silero échoué, audio renvoyé brut")
        return audio
    if not ts:
        # Aucune parole détectée par silero : on laisse faster-whisper trancher
        # plutôt que de renvoyer un audio vide (qui serait jugé « trop court »).
        return audio
    start = ts[0]["start"]
    end = ts[-1]["end"]
    return audio[start:end]


_VAD_CACHE = {}


def _vad_model():
    if "m" not in _VAD_CACHE:
        from silero_vad import load_silero_vad
        _VAD_CACHE["m"] = load_silero_vad()
    return _VAD_CACHE["m"]

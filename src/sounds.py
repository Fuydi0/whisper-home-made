import math
import struct
import wave
from pathlib import Path

from src.paths import user_data_dir, bundle_dir

# Sons : on les écrit dans user_data_dir (toujours writable),
# sauf si une version pré-générée existe dans bundle_dir (release).
SOUNDS_DIR = user_data_dir() / "sounds"
_BUNDLED_SOUNDS = bundle_dir() / "sounds"

START_WAV = SOUNDS_DIR / "start.wav"
STOP_WAV = SOUNDS_DIR / "stop.wav"

SAMPLE_RATE = 44100


def _gen_pop(path: Path, freq: float, duration_ms: int = 110,
             attack_ms: int = 6, decay_ms: int = 90):
    """Generate a soft pop sound: sine + slight overtone, with envelope."""
    n_total = int(SAMPLE_RATE * duration_ms / 1000)
    n_attack = int(SAMPLE_RATE * attack_ms / 1000)
    n_decay = int(SAMPLE_RATE * decay_ms / 1000)
    samples = []
    for i in range(n_total):
        t = i / SAMPLE_RATE
        # Pop: fundamental + soft second harmonic, slight pitch glide down
        glide = 1.0 - (i / n_total) * 0.15
        s = (
            0.7 * math.sin(2 * math.pi * freq * glide * t)
            + 0.18 * math.sin(2 * math.pi * freq * 2 * glide * t)
        )
        # Envelope (attack/decay exponentiel)
        if i < n_attack:
            env = i / max(1, n_attack)
        else:
            j = i - n_attack
            env = math.exp(-3.5 * j / max(1, n_decay))
        samples.append(int(s * env * 0.55 * 32767))

    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"".join(struct.pack("<h", s) for s in samples))


def _copy_bundled_if_present(name: str, target: Path) -> bool:
    src = _BUNDLED_SOUNDS / name
    if src.exists() and not target.exists():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(src.read_bytes())
            return True
        except Exception:
            return False
    return False


def ensure_sounds_exist():
    if not START_WAV.exists():
        if not _copy_bundled_if_present("start.wav", START_WAV):
            _gen_pop(START_WAV, freq=520.0, duration_ms=110)
    if not STOP_WAV.exists():
        if not _copy_bundled_if_present("stop.wav", STOP_WAV):
            _gen_pop(STOP_WAV, freq=380.0, duration_ms=130)


def play_start():
    ensure_sounds_exist()
    _play_async(START_WAV)


def play_stop():
    ensure_sounds_exist()
    _play_async(STOP_WAV)


def _play_async(path: Path):
    import winsound
    try:
        winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception:
        pass

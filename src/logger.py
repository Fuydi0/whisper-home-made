import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from src.paths import user_data_dir

LOG_DIR = user_data_dir()
LOG_FILE = LOG_DIR / "app.log"


def setup(level: int = logging.INFO) -> logging.Logger:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("whisper-home-made")
    if logger.handlers:
        return logger
    logger.setLevel(level)
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fh = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    # Aussi en console (utile en dev, ignoré sous pythonw)
    try:
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(fmt)
        logger.addHandler(sh)
    except Exception:
        pass
    return logger


def get(name: str = "whisper-home-made") -> logging.Logger:
    return logging.getLogger(name)

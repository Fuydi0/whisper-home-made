from PySide6.QtCore import QThread, Signal


class TranscribeWorker(QThread):
    """Run transcription in a worker thread, emitting partial segments and
    final result back to the UI thread."""

    partial = Signal(str)
    finished_ok = Signal(str, float)  # text, transcribe_seconds
    failed = Signal(str)

    def __init__(self, transcriber, audio):
        super().__init__()
        self.transcriber = transcriber
        self.audio = audio

    def run(self):
        import time
        try:
            t0 = time.time()
            text = self.transcriber.transcribe_streaming(
                self.audio,
                on_segment=lambda acc: self.partial.emit(acc),
            )
            self.finished_ok.emit(text, time.time() - t0)
        except Exception as e:
            self.failed.emit(str(e))

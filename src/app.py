import sys
import threading
import time

from PySide6.QtCore import QObject, Signal, Slot, QTimer, Qt
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMessageBox

from src import config, history, sounds
from src.audio import Recorder, trim_with_vad
from src.inject import inject
from src.logger import setup as setup_logging, get as get_logger
from src.transcribe import Transcriber
from src.ui.overlay import Overlay
from src.ui.tray import Tray
from src.ui.settings import SettingsWindow
from src.ui.model_loader import ModelLoaderThread
from src.ui.onboarding import OnboardingDialog
from src.ui.transcribe_worker import TranscribeWorker

log = get_logger()


class HotkeyBridge(QObject):
    pressed = Signal()       # main hotkey pressed
    released = Signal()      # main hotkey released (push-to-talk)
    cancel = Signal()        # cancel key pressed
    reinject = Signal()      # reinject last text


class HotkeyThread(threading.Thread):
    """Listens for the main hotkey, cancel key and reinject key.

    Stoppable via stop(); the listener is then closed cleanly.
    """

    def __init__(self, key_name: str, cancel_key: str, reinject_key: str,
                 bridge: HotkeyBridge):
        super().__init__(daemon=True)
        self.key_name = key_name
        self.cancel_key = cancel_key
        self.reinject_key = reinject_key
        self.bridge = bridge
        self._down = False
        self._listener = None

    def _resolve(self, name: str):
        from pynput import keyboard
        n = (name or "").lower().strip()
        if not n:
            return None
        if "+" in n:
            return n
        special = getattr(keyboard.Key, n, None)
        if special is not None:
            return special
        try:
            return keyboard.KeyCode.from_char(n)
        except Exception:
            return None

    def stop(self):
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass

    def run(self):
        from pynput import keyboard

        target = self._resolve(self.key_name)
        cancel_target = self._resolve(self.cancel_key)
        reinject_target = self._resolve(self.reinject_key)
        is_combo = isinstance(target, str)
        combo_keys = set(target.split("+")) if is_combo else set()
        modifiers_held = set()

        def key_to_name(key):
            if isinstance(key, keyboard.Key):
                return key.name
            if isinstance(key, keyboard.KeyCode) and key.char:
                return key.char.lower()
            return ""

        def matches(key, t):
            if t is None:
                return False
            if isinstance(t, keyboard.Key):
                return key == t
            if isinstance(key, keyboard.KeyCode) and key.char and isinstance(t, keyboard.KeyCode):
                return key.char.lower() == t.char.lower()
            return False

        def on_press(key):
            name = key_to_name(key)
            if matches(key, cancel_target):
                self.bridge.cancel.emit()
                return
            if matches(key, reinject_target):
                self.bridge.reinject.emit()
                return
            if is_combo:
                if name in ("ctrl", "ctrl_l", "ctrl_r"):
                    modifiers_held.add("ctrl")
                if name in ("alt", "alt_l", "alt_r", "alt_gr"):
                    modifiers_held.add("alt")
                if name in ("shift", "shift_l", "shift_r"):
                    modifiers_held.add("shift")
                main_key = [k for k in combo_keys if k not in ("ctrl", "alt", "shift")]
                if main_key and name == main_key[0]:
                    needed = combo_keys - {main_key[0]}
                    if needed.issubset(modifiers_held) and not self._down:
                        self._down = True
                        self.bridge.pressed.emit()
            else:
                if matches(key, target) and not self._down:
                    self._down = True
                    self.bridge.pressed.emit()

        def on_release(key):
            name = key_to_name(key)
            if is_combo:
                if name in ("ctrl", "ctrl_l", "ctrl_r"):
                    modifiers_held.discard("ctrl")
                if name in ("alt", "alt_l", "alt_r", "alt_gr"):
                    modifiers_held.discard("alt")
                if name in ("shift", "shift_l", "shift_r"):
                    modifiers_held.discard("shift")
                main_key = [k for k in combo_keys if k not in ("ctrl", "alt", "shift")]
                if main_key and name == main_key[0] and self._down:
                    self._down = False
                    self.bridge.released.emit()
            else:
                if matches(key, target) and self._down:
                    self._down = False
                    self.bridge.released.emit()

        listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        self._listener = listener
        listener.start()
        listener.join()


class App(QObject):
    def __init__(self):
        super().__init__()
        self.cfg = config.load()
        m = self.cfg["model"]
        a = self.cfg["audio"]

        self.qapp = QApplication.instance() or QApplication(sys.argv)
        # Force le style Fusion + palette light explicite pour que notre QSS
        # soit respecté à 100%. Le style natif Windows (Fluent) override parfois
        # background-color et casse les boutons primaires (texte blanc invisible).
        self.qapp.setStyle("Fusion")
        from PySide6.QtGui import QPalette, QColor
        pal = QPalette()
        pal.setColor(QPalette.Window, QColor("#F5F6F8"))
        pal.setColor(QPalette.WindowText, QColor("#15171C"))
        pal.setColor(QPalette.Base, QColor("#FFFFFF"))
        pal.setColor(QPalette.AlternateBase, QColor("#FAFAFC"))
        pal.setColor(QPalette.Text, QColor("#15171C"))
        pal.setColor(QPalette.Button, QColor("#FFFFFF"))
        pal.setColor(QPalette.ButtonText, QColor("#15171C"))
        pal.setColor(QPalette.Highlight, QColor("#3478F6"))
        pal.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
        pal.setColor(QPalette.PlaceholderText, QColor("#9097A3"))
        pal.setColor(QPalette.ToolTipBase, QColor("#15171C"))
        pal.setColor(QPalette.ToolTipText, QColor("#FFFFFF"))
        self.qapp.setPalette(pal)
        self.qapp.setQuitOnLastWindowClosed(False)

        # La zone de notification (system tray) est l'unique point d'entrée vers
        # les Paramètres. Si elle est indisponible, on prévient l'utilisateur
        # mais on laisse l'app tourner (le hotkey reste fonctionnel).
        if not QSystemTrayIcon.isSystemTrayAvailable():
            log.warning("zone de notification (system tray) indisponible")
            QMessageBox.warning(
                None, "Whisper Home Made",
                "La zone de notification Windows n'est pas disponible.\n\n"
                "L'application va quand même se lancer et le raccourci clavier "
                "fonctionnera, mais l'icône et le menu Paramètres risquent de ne "
                "pas s'afficher. Active la zone de notification dans les "
                "paramètres Windows pour un confort optimal."
            )

        self.tray = Tray()
        self.tray.open_settings.connect(self._show_settings)
        self.tray.quit_requested.connect(self._quit)

        self.overlay = Overlay()
        self.overlay.set_hotkey(self.cfg["hotkey"]["key"])
        self.overlay.set_cancel_key(self.cfg["hotkey"].get("cancel_key", "esc"))
        self.settings_window: SettingsWindow | None = None

        self.recorder = Recorder(samplerate=a["samplerate"], channels=a["channels"])
        self.transcriber: Transcriber | None = None
        self._busy = threading.Lock()
        self._recording = False
        self._record_t0 = 0.0
        self._last_duration = 0.0
        self._last_text = ""
        self._transcribe_worker: TranscribeWorker | None = None
        self._level_timer = QTimer()
        self._level_timer.setInterval(50)
        self._level_timer.timeout.connect(self._sample_level)

        self.bridge = HotkeyBridge()
        self.bridge.pressed.connect(self._on_hotkey_press)
        self.bridge.released.connect(self._on_hotkey_release)
        self.bridge.cancel.connect(self._on_cancel)
        self.bridge.reinject.connect(self._on_reinject)
        self.hotkey_thread: HotkeyThread | None = None
        self._start_hotkey_thread()
        self._cancelled = False

        # Onboarding au premier lancement
        if not self.cfg["runtime"].get("onboarded", False):
            self._run_onboarding()
            self.cfg = config.load()
            m = self.cfg["model"]

        # Load initial model
        self._loader: ModelLoaderThread | None = None
        self._start_model_load(m["name"])

    def _run_onboarding(self):
        dlg = OnboardingDialog(
            default_model=self.cfg["model"].get("name", "large-v3-turbo"),
            default_language=self.cfg["model"].get("language", "fr"),
        )
        dlg.exec()
        if dlg.result_choice:
            model_id, lang = dlg.result_choice
            self.cfg["model"]["name"] = model_id
            self.cfg["model"]["language"] = lang
            # On ne marque « onboarded » que si l'utilisateur a validé son choix.
            # S'il a fait « Plus tard », l'accueil sera re-proposé au prochain
            # lancement (l'app démarre quand même avec le modèle par défaut).
            self.cfg["runtime"]["onboarded"] = True
        config.save(self.cfg)

    # ---- Model lifecycle ----
    def _start_model_load(self, model_id: str):
        m = self.cfg["model"]
        self.tray.set_busy()
        self.tray.notify("Whisper", f"Chargement du modèle {model_id}…")
        self._loader = ModelLoaderThread(
            name=model_id, device=m["device"], compute_type=m["compute_type"],
            language=m["language"], beam_size=m["beam_size"],
            initial_prompt=m.get("initial_prompt", ""),
            warmup=self.cfg["runtime"].get("warmup_on_start", True),
        )
        self._loader.progress.connect(self._on_loader_progress)
        self._loader.finished_ok.connect(self._on_loader_done)
        self._loader.failed.connect(self._on_loader_failed)
        self._loader.start()

    @Slot(str)
    def _on_loader_progress(self, msg: str):
        if self.settings_window:
            self.settings_window.on_model_progress(msg)
        log.info(msg)

    @Slot(object)
    def _on_loader_done(self, t):
        old = self.transcriber
        self.transcriber = t
        if old is not None:
            old.unload()
        self.tray.set_idle()
        where = "GPU" if getattr(t, "device", "") == "cuda" else "CPU"
        self.tray.notify("Whisper", f"Modèle {t.name} prêt ({where})")
        if t.fell_back:
            self.tray.notify(
                "Whisper",
                "Aucun GPU NVIDIA détecté : transcription sur le processeur (CPU)."
            )
        if self.settings_window:
            self.settings_window.on_model_loaded()
            self.settings_window.update_app_state({"model": t.name})
            self.settings_window.set_device_label(getattr(t, "device", "cpu"))

    @Slot(str)
    def _on_loader_failed(self, err: str):
        self.tray.set_idle()
        self.tray.notify("Whisper", f"Échec : {err}")
        if self.settings_window:
            self.settings_window.on_model_failed(err)

    # ---- Hotkey handlers ----
    def _mode(self) -> str:
        return self.cfg["hotkey"].get("mode", "toggle")

    def _start_recording(self):
        if self.transcriber is None:
            self.tray.notify("Whisper", "Modèle pas encore prêt, patiente un instant…")
            return
        if not self._busy.acquire(blocking=False):
            # Une transcription précédente tient encore le verrou : on prévient
            # au lieu d'ignorer silencieusement l'appui.
            self.tray.notify("Whisper", "Transcription en cours, patiente…")
            return
        try:
            self._recording = True
            self._cancelled = False
            self._record_t0 = time.time()
            if self.cfg["runtime"].get("beep", True):
                sounds.play_start()
            self.recorder.start()
            if self.cfg.get("ui", {}).get("overlay_enabled", True):
                self.overlay.show_recording()
                self._level_timer.start()
            self.tray.set_recording()
        except Exception:
            log.exception("erreur start")
            self._recording = False
            if self._busy.locked():
                self._busy.release()

    def _finalize_recording(self):
        if not self._recording:
            return
        self._recording = False
        self._level_timer.stop()
        try:
            audio = self.recorder.stop()
            self._last_duration = time.time() - self._record_t0
            if self.cfg["runtime"].get("beep", True):
                sounds.play_stop()

            if self._cancelled:
                log.info("enregistrement annulé")
                self._cleanup_after_recording()
                return

            v = self.cfg["vad"]
            if v.get("enabled", True):
                audio = trim_with_vad(audio, self.cfg["audio"]["samplerate"],
                                      v.get("threshold", 0.5),
                                      v.get("min_silence_ms", 300))
            sr = self.cfg["audio"]["samplerate"]
            if audio.size < sr // 4:
                log.info("trop court, ignoré")
                self.tray.notify("Whisper", "Enregistrement trop court")
                self._cleanup_after_recording()
                return

            # Lance la transcription dans un worker thread
            self.overlay.show_transcribing()
            self.tray.set_busy()
            self._transcribe_worker = TranscribeWorker(self.transcriber, audio)
            self._transcribe_worker.partial.connect(self._on_transcribe_partial)
            self._transcribe_worker.finished_ok.connect(self._on_transcribe_done)
            self._transcribe_worker.failed.connect(self._on_transcribe_failed)
            self._transcribe_worker.start()
        except Exception:
            log.exception("erreur dans _finalize_recording")
            self._cleanup_after_recording()

    def _cleanup_after_recording(self):
        self.overlay.hide_overlay()
        self.tray.set_idle()
        if self._busy.locked():
            self._busy.release()

    @Slot(str)
    def _on_transcribe_partial(self, text: str):
        if text:
            self.overlay.set_streaming_text(text)

    @Slot(str, float)
    def _on_transcribe_done(self, text: str, tt: float):
        try:
            # On ne loggue PAS le texte dicté en clair (vie privée) : seulement
            # sa longueur. Le contenu reste disponible en niveau DEBUG si besoin.
            log.info(f"transcrit en {tt:.2f}s ({len(text)} caractères)")
            log.debug(f"texte transcrit : {text!r}")
            if text:
                inj = self.cfg["inject"]
                result = inject(text, method=inj.get("method", "clipboard"),
                                keep_in_clipboard=inj.get("keep_in_clipboard", True))
                if not result["ok"]:
                    log.error(f"injection échouée : {result['error']}")
                    self.tray.notify(
                        "Whisper",
                        "Injection impossible — texte dans le presse-papier (Ctrl+V)"
                    )
                elif result["fallback"]:
                    log.warning(f"fallback {result['method']} : {result['error']}")
                history.append(text, self.transcriber.name, self._last_duration, tt,
                               max_entries=self.cfg["runtime"].get("history_max", 50))
                self._last_text = text
                if self.settings_window:
                    self.settings_window.refresh_history()
            else:
                self.tray.notify("Whisper", "Rien transcrit")
        finally:
            self._cleanup_after_recording()

    @Slot(str)
    def _on_transcribe_failed(self, err: str):
        log.error(f"transcription échouée : {err}")
        self.tray.notify("Whisper", f"Transcription échouée : {err}")
        self._cleanup_after_recording()

    @Slot()
    def _on_hotkey_press(self):
        if self._mode() == "toggle":
            if self._recording:
                self._finalize_recording()
            else:
                self._start_recording()
        else:
            self._start_recording()

    @Slot()
    def _on_hotkey_release(self):
        if self._mode() == "push_to_talk":
            self._finalize_recording()

    @Slot()
    def _on_cancel(self):
        if not self._recording:
            return
        self._cancelled = True
        log.info("cancel demandé")
        self._finalize_recording()

    @Slot()
    def _on_reinject(self):
        """Re-inject the last successfully transcribed text."""
        if not self._last_text:
            self.tray.notify("Whisper", "Aucune transcription récente à ré-injecter")
            return
        log.info("ré-injection du dernier texte transcrit")
        log.debug(f"texte ré-injecté : {self._last_text!r}")
        inj = self.cfg["inject"]
        result = inject(self._last_text, method=inj.get("method", "clipboard"),
                        keep_in_clipboard=inj.get("keep_in_clipboard", True))
        if not result["ok"]:
            self.tray.notify(
                "Whisper",
                "Ré-injection impossible — texte dans le presse-papier (Ctrl+V)"
            )

    # ---- Hotkey thread management ----
    def _start_hotkey_thread(self):
        self.hotkey_thread = HotkeyThread(
            self.cfg["hotkey"]["key"],
            self.cfg["hotkey"].get("cancel_key", "esc"),
            self.cfg["hotkey"].get("reinject_key", "f9"),
            self.bridge,
        )
        self.hotkey_thread.start()

    def _restart_hotkey_thread(self):
        if self.hotkey_thread is not None:
            self.hotkey_thread.stop()
            self.hotkey_thread.join(timeout=1.0)
        self._start_hotkey_thread()
        log.info(f"hotkey thread redémarré "
                 f"(record={self.cfg['hotkey']['key']}, "
                 f"cancel={self.cfg['hotkey'].get('cancel_key')}, "
                 f"reinject={self.cfg['hotkey'].get('reinject_key')})")

    def _sample_level(self):
        try:
            self.overlay.push_level(self.recorder.current_level())
        except Exception:
            pass

    # ---- Settings window ----
    @Slot()
    def _show_settings(self):
        if self.settings_window is None:
            state = {"model": self.transcriber.name if self.transcriber else None}
            self.settings_window = SettingsWindow(self.cfg, app_state=state)
            self.settings_window.model_change_requested.connect(self._on_model_change)
            self.settings_window.config_changed.connect(self._on_config_changed)
        else:
            self.settings_window.update_app_state({
                "model": self.transcriber.name if self.transcriber else None
            })
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()

    @Slot(str)
    def _on_model_change(self, model_id: str):
        self._start_model_load(model_id)

    @Slot()
    def _on_config_changed(self):
        # Reload from disk to be safe
        old = getattr(self, "_last_hotkey_snapshot", None)
        self.cfg = config.load()
        if self.settings_window:
            self.settings_window.cfg = self.cfg
        self.overlay.set_hotkey(self.cfg["hotkey"]["key"])
        self.overlay.set_cancel_key(self.cfg["hotkey"].get("cancel_key", "esc"))

        # Si une touche a changé, on redémarre le thread proprement
        snap = (
            self.cfg["hotkey"].get("key"),
            self.cfg["hotkey"].get("cancel_key"),
            self.cfg["hotkey"].get("reinject_key"),
        )
        if old != snap:
            self._restart_hotkey_thread()
        self._last_hotkey_snapshot = snap

    @Slot()
    def _quit(self):
        self.qapp.quit()

    def run(self) -> int:
        return self.qapp.exec()


def main():
    setup_logging()
    log.info("=== Whisper Home Made — démarrage ===")
    log.info(f"fichier de configuration : {config.CONFIG_PATH}")
    app = App()
    sys.exit(app.run())


if __name__ == "__main__":
    main()

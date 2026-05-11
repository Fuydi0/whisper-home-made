from PySide6.QtCore import Signal, Qt, QTimer, QRectF
from PySide6.QtGui import QFont, QPainter, QColor, QBrush, QPen
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton, QFrame
)

from src import config, sounds
from src.audio import Recorder
from src.ui.components import Card, SectionTitle


class LevelMeter(QFrame):
    """Jauge horizontale de niveau micro, avec dégradé vert→jaune→rouge."""

    HEIGHT = 24
    SEGMENTS = 30

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(self.HEIGHT)
        self.setMinimumWidth(220)
        self._level = 0.0
        self._smoothed = 0.0
        self.setObjectName("LevelMeter")

    def set_level(self, level: float):
        self._level = max(0.0, min(1.0, level))
        # Lissage exponentiel pour éviter le clignotement
        self._smoothed = max(self._level, self._smoothed * 0.85)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(0, 0, self.width(), self.height())

        # Fond track
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#E0E2E7"))
        p.drawRoundedRect(rect, 6, 6)

        # Segments éclairés
        seg_w = (self.width() - 4) / self.SEGMENTS
        active = int(self._smoothed * self.SEGMENTS)
        for i in range(active):
            ratio = i / max(1, self.SEGMENTS - 1)
            if ratio < 0.6:
                color = QColor("#22C55E")    # vert
            elif ratio < 0.85:
                color = QColor("#E0A93A")    # jaune
            else:
                color = QColor("#DC2626")    # rouge
            x = 2 + i * seg_w
            p.setBrush(color)
            p.drawRoundedRect(
                QRectF(x, 4, seg_w - 2, self.height() - 8),
                3, 3
            )


class SoundPage(QWidget):
    config_changed = Signal()

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("Sound")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel("Sons de feedback début/fin et test du micro.")
        sub.setObjectName("CardSubtitle")
        root.addWidget(sub)

        # ---- Mic test ----
        root.addWidget(SectionTitle("Test micro"))
        mic_card = Card()

        meter_row = QHBoxLayout()
        meter_row.setContentsMargins(0, 0, 0, 0)
        meter_row.setSpacing(12)
        self.meter = LevelMeter()
        meter_row.addWidget(self.meter, stretch=1)

        self.mic_btn = QPushButton("Démarrer")
        self.mic_btn.setObjectName("PrimaryButton")
        self.mic_btn.setCheckable(True)
        self.mic_btn.toggled.connect(self._toggle_mic)
        meter_row.addWidget(self.mic_btn)
        mic_card.add_row(
            "Niveau du micro",
            None,
            "Lance le test pour vérifier que ton micro capte bien."
        )
        # On insère la jauge dans le body de la card en remplaçant la dernière row
        # (truc plus simple : on ajoute la row à la main)
        mic_card._body.addLayout(meter_row)

        info = QLabel(
            "Si la jauge ne bouge pas quand tu parles, vérifie ton micro système "
            "dans <i>Paramètres Windows → Son → Entrée</i>."
        )
        info.setObjectName("CardSubtitle")
        info.setWordWrap(True)
        mic_card.add(info)

        root.addWidget(mic_card)

        # ---- Audio feedback ----
        root.addWidget(SectionTitle("Audio Feedback"))
        card = Card()

        self.beep_chk = QCheckBox("Activer")
        self.beep_chk.setChecked(cfg["runtime"].get("beep", True))
        self.beep_chk.toggled.connect(self._save_beep)
        card.add_row(
            "Bips audio début / fin",
            self.beep_chk,
            "Petit son lors du début et de la fin de l'enregistrement."
        )

        test_row = QHBoxLayout()
        test_row.addStretch()
        start_btn = QPushButton("▶  Tester son de début")
        start_btn.clicked.connect(sounds.play_start)
        stop_btn = QPushButton("⏹  Tester son de fin")
        stop_btn.clicked.connect(sounds.play_stop)
        test_row.addWidget(start_btn)
        test_row.addWidget(stop_btn)
        card._body.addLayout(test_row)

        root.addWidget(card)

        root.addStretch()

        # Capture micro pour la jauge
        self._mic_recorder: Recorder | None = None
        self._mic_timer = QTimer(self)
        self._mic_timer.setInterval(50)
        self._mic_timer.timeout.connect(self._sample)

    def _toggle_mic(self, checked: bool):
        if checked:
            try:
                self._mic_recorder = Recorder(
                    samplerate=self.cfg["audio"]["samplerate"],
                    channels=self.cfg["audio"]["channels"],
                )
                self._mic_recorder.start()
                self._mic_timer.start()
                self.mic_btn.setText("Arrêter")
            except Exception as e:
                self.mic_btn.setChecked(False)
                self.mic_btn.setText("Démarrer")
                from src.logger import get
                get().exception("mic test start failed")
        else:
            self._stop_mic()
            self.mic_btn.setText("Démarrer")

    def _sample(self):
        if self._mic_recorder is None:
            return
        self.meter.set_level(self._mic_recorder.current_level())

    def _stop_mic(self):
        self._mic_timer.stop()
        if self._mic_recorder is not None:
            try:
                self._mic_recorder.stop()
            except Exception:
                pass
            self._mic_recorder = None
        self.meter.set_level(0.0)

    def hideEvent(self, event):
        # Coupe le micro quand on quitte la page
        if self.mic_btn.isChecked():
            self.mic_btn.setChecked(False)
        super().hideEvent(event)

    def _save_beep(self):
        self.cfg["runtime"]["beep"] = self.beep_chk.isChecked()
        config.save(self.cfg)
        self.config_changed.emit()

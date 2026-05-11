from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox, QPushButton
)

from src import config, autostart
from src.ui.components import Card, SectionTitle, KeyCaptureButton


class ConfigurationPage(QWidget):
    config_changed = Signal()

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("Configuration")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel("Hotkeys, comportement de saisie et options système.")
        sub.setObjectName("CardSubtitle")
        root.addWidget(sub)

        # ---- Hotkeys ----
        root.addWidget(SectionTitle("Hotkeys"))
        hk_card = Card()

        self.hotkey_btn = KeyCaptureButton(cfg["hotkey"]["key"])
        hk_card.add_row(
            "Touche d'enregistrement",
            self.hotkey_btn,
            "Clique puis appuie sur la touche / combinaison désirée."
        )

        self.cancel_btn = KeyCaptureButton(cfg["hotkey"].get("cancel_key", "esc"))
        hk_card.add_row(
            "Touche d'annulation",
            self.cancel_btn,
            "Pressée pendant l'enregistrement, annule sans transcrire."
        )

        self.reinject_btn = KeyCaptureButton(cfg["hotkey"].get("reinject_key", "f9"))
        hk_card.add_row(
            "Touche de ré-injection",
            self.reinject_btn,
            "Ré-injecte la dernière transcription dans la fenêtre active."
        )

        self.mode_combo = QComboBox()
        self.mode_combo.addItem("Push-to-talk (maintenir)", "push_to_talk")
        self.mode_combo.addItem("Toggle (appuyer / appuyer)", "toggle")
        i = self.mode_combo.findData(cfg["hotkey"].get("mode", "push_to_talk"))
        if i >= 0:
            self.mode_combo.setCurrentIndex(i)
        self.mode_combo.setMinimumWidth(220)
        hk_card.add_row("Mode d'activation", self.mode_combo)

        root.addWidget(hk_card)

        # ---- Saisie ----
        root.addWidget(SectionTitle("Saisie du texte"))
        inj_card = Card()

        self.inject_combo = QComboBox()
        self.inject_combo.addItem("Coller (Ctrl+V)", "clipboard")
        self.inject_combo.addItem("SendInput Unicode", "unicode")
        i = self.inject_combo.findData(cfg["inject"].get("method", "clipboard"))
        if i >= 0:
            self.inject_combo.setCurrentIndex(i)
        self.inject_combo.setMinimumWidth(220)
        inj_card.add_row(
            "Méthode d'injection",
            self.inject_combo,
            "Clipboard est plus rapide ; Unicode tape touche par touche (compat. apps strictes)."
        )

        self.keep_clip = QCheckBox("Activer")
        self.keep_clip.setChecked(cfg["inject"].get("keep_in_clipboard", True))
        inj_card.add_row(
            "Garder dans le presse-papier",
            self.keep_clip,
            "Le transcript reste accessible via Win+V (historique presse-papier Windows)."
        )

        root.addWidget(inj_card)

        # ---- Système ----
        root.addWidget(SectionTitle("Système"))
        sys_card = Card()

        self.autostart_chk = QCheckBox("Activer")
        self.autostart_chk.setChecked(autostart.is_enabled())
        sys_card.add_row(
            "Lancer au démarrage de Windows",
            self.autostart_chk,
            "L'app se lance automatiquement avec ta session."
        )

        root.addWidget(sys_card)

        # ---- Save ----
        save_row = QHBoxLayout()
        save_row.addStretch()
        save_btn = QPushButton("Enregistrer les changements")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._save)
        save_row.addWidget(save_btn)
        root.addLayout(save_row)

        info = QLabel(
            "Les changements de hotkeys s'appliquent immédiatement."
        )
        info.setObjectName("CardSubtitle")
        info.setAlignment(Qt.AlignRight)
        root.addWidget(info)

        root.addStretch()

    def _save(self):
        self.cfg["hotkey"]["key"] = self.hotkey_btn.value() or "f8"
        self.cfg["hotkey"]["mode"] = self.mode_combo.currentData()
        self.cfg["hotkey"]["cancel_key"] = self.cancel_btn.value() or "esc"
        self.cfg["hotkey"]["reinject_key"] = self.reinject_btn.value() or "f9"
        self.cfg["inject"]["method"] = self.inject_combo.currentData()
        self.cfg["inject"]["keep_in_clipboard"] = self.keep_clip.isChecked()
        config.save(self.cfg)
        if self.autostart_chk.isChecked():
            autostart.enable()
        else:
            autostart.disable()
        self.config_changed.emit()

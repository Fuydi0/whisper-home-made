from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton,
    QFormLayout, QFrame,
)

from src.models_catalog import CATALOG, by_id
from src.ui import theme


class OnboardingDialog(QDialog):
    """Dialogue de premier lancement. Renvoie le couple (model_id, language)
    via la propriété `result_choice` quand l'utilisateur valide. Annulé = None.
    """

    def __init__(self, default_model: str = "small",
                 default_language: str = "fr"):
        super().__init__()
        self.setWindowTitle("Bienvenue dans Whisper Home Made")
        self.setModal(True)
        self.resize(560, 540)
        theme.apply(self)
        self.result_choice: tuple[str, str] | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("Bienvenue 👋")
        title.setFont(QFont("Segoe UI", 20, QFont.DemiBold))
        root.addWidget(title)

        subtitle = QLabel(
            "Whisper Home Made transcrit ta voix 100% en local sur ta machine "
            "(carte graphique NVIDIA utilisée automatiquement si disponible, sinon "
            "le processeur). Choisis ton modèle de départ et ta langue, et c'est parti."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #9fa3ad; font-size: 13px;")
        root.addWidget(subtitle)

        # Séparateur
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.HLine)
        sep1.setStyleSheet("color: #2c2e35; background: #2c2e35; max-height: 1px;")
        root.addWidget(sep1)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.model_combo = QComboBox()
        for m in CATALOG:
            self.model_combo.addItem(m["label"], m["id"])
        idx = self.model_combo.findData(default_model)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        self.model_combo.currentIndexChanged.connect(self._refresh_info)
        form.addRow("Modèle", self.model_combo)

        self.lang_combo = QComboBox()
        for code, label in [("fr", "Français"), ("en", "Anglais"),
                            ("auto", "Détection auto"), ("es", "Espagnol"),
                            ("de", "Allemand"), ("it", "Italien")]:
            self.lang_combo.addItem(label, code)
        idx = self.lang_combo.findData(default_language)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        form.addRow("Langue", self.lang_combo)

        root.addLayout(form)

        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet(
            "color: #9fa3ad; background: #25272d; padding: 12px; border-radius: 6px;"
        )
        root.addWidget(self.info_label)
        self._refresh_info()

        # Tips d'utilisation
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("color: #2c2e35; background: #2c2e35; max-height: 1px;")
        root.addWidget(sep2)

        tips = QLabel(
            "<b>Comment ça marche</b><br>"
            "• Appuie sur <b>Ctrl+Espace</b> pour démarrer, ré-appuie pour "
            "transcrire (modifiable dans Configuration).<br>"
            "• <b>Esc</b> pendant l'enregistrement annule.<br>"
            "• Sans carte graphique NVIDIA, privilégie un petit modèle "
            "(<b>Small</b> ou <b>Base</b>) : les gros modèles sont lents sur "
            "processeur.<br>"
            "• Tu peux changer raccourci, langue, modèle et vocabulaire à tout "
            "moment depuis l'icône dans la barre des tâches."
        )
        tips.setWordWrap(True)
        tips.setTextFormat(Qt.RichText)
        tips.setStyleSheet("color: #d0d2d8; font-size: 12px; line-height: 1.6;")
        root.addWidget(tips)

        root.addStretch()

        # Boutons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Plus tard")
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("Commencer")
        ok_btn.setDefault(True)
        ok_btn.setStyleSheet(
            "background-color: #4a6fb0; border-color: #5a7fc0; padding: 10px 22px;"
        )
        ok_btn.clicked.connect(self._on_start)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(ok_btn)
        root.addLayout(btn_row)

    def _refresh_info(self):
        m = by_id(self.model_combo.currentData())
        if not m:
            self.info_label.setText("")
            return
        self.info_label.setText(
            f"<b>{m['label']}</b> — Téléchargement initial : ~{m['size_mb']} Mo "
            f"(une seule fois, nécessite Internet)<br>"
            f"<span style='color:#9fa3ad'>{m['desc']}</span>"
        )

    def _on_start(self):
        self.result_choice = (
            self.model_combo.currentData(),
            self.lang_combo.currentData(),
        )
        self.accept()

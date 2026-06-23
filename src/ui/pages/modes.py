from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton,
    QProgressBar, QMessageBox
)

from src import config
from src.models_catalog import CATALOG, by_id
from src.ui.components import Card, SectionTitle, hr


class ModesPage(QWidget):
    model_change_requested = Signal(str)
    config_changed = Signal()

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("Modes")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel("Configure le modèle de transcription et la langue.")
        sub.setObjectName("CardSubtitle")
        root.addWidget(sub)

        # ---- Card Modèle ----
        root.addWidget(SectionTitle("Modèle"))
        model_card = Card()

        self.model_combo = QComboBox()
        for m in CATALOG:
            self.model_combo.addItem(m["label"], m["id"])
        idx = self.model_combo.findData(cfg["model"]["name"])
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        self.model_combo.setMinimumWidth(220)
        self.model_combo.currentIndexChanged.connect(self._refresh_model_info)
        model_card.add_row(
            "Modèle de reconnaissance",
            self.model_combo,
            help_text="Plus gros = plus précis, mais plus lent et plus de VRAM."
        )

        self.model_info = QLabel()
        self.model_info.setWordWrap(True)
        self.model_info.setObjectName("CardSubtitle")
        self.model_info.setContentsMargins(2, 4, 2, 0)
        model_card.add(hr())
        model_card.add(self.model_info)

        # ---- Matériel (device) ----
        model_card.add(hr())
        self.device_combo = QComboBox()
        self.device_combo.addItem("Automatique (GPU si disponible, sinon CPU)", "auto")
        self.device_combo.addItem("Carte graphique NVIDIA (GPU)", "cuda")
        self.device_combo.addItem("Processeur (CPU)", "cpu")
        i = self.device_combo.findData(cfg["model"].get("device", "auto"))
        if i >= 0:
            self.device_combo.setCurrentIndex(i)
        self.device_combo.setMinimumWidth(220)
        model_card.add_row(
            "Matériel",
            self.device_combo,
            help_text="« Automatique » convient à tout le monde. Le GPU n'accélère "
                      "que si tu as une carte NVIDIA récente ; sinon, reste sur CPU."
        )

        # Bouton + progress
        btn_row = QHBoxLayout()
        self.apply_btn = QPushButton("Appliquer ce modèle")
        self.apply_btn.setObjectName("PrimaryButton")
        self.apply_btn.clicked.connect(self._on_apply_model)
        btn_row.addStretch()
        btn_row.addWidget(self.apply_btn)
        model_card.add(hr())
        model_card._body.addLayout(btn_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        model_card.add(self.progress)

        self.progress_label = QLabel("")
        self.progress_label.setStyleSheet("color: #3478F6; background: transparent;")
        model_card.add(self.progress_label)

        root.addWidget(model_card)

        # ---- Card Langue ----
        root.addWidget(SectionTitle("Langue"))
        lang_card = Card()
        self.lang_combo = QComboBox()
        for code, label in [("fr", "Français"), ("en", "Anglais"),
                            ("auto", "Détection auto"), ("es", "Espagnol"),
                            ("de", "Allemand"), ("it", "Italien"),
                            ("pt", "Portugais"), ("nl", "Néerlandais")]:
            self.lang_combo.addItem(label, code)
        idx = self.lang_combo.findData(cfg["model"].get("language", "fr"))
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.setMinimumWidth(220)
        self.lang_combo.currentIndexChanged.connect(self._save_lang)
        lang_card.add_row(
            "Langue principale",
            self.lang_combo,
            help_text="Si tu changes de langue souvent, choisis « Détection auto » (plus lent)."
        )
        root.addWidget(lang_card)

        root.addStretch()
        self._refresh_model_info()

    def _refresh_model_info(self):
        m = by_id(self.model_combo.currentData())
        if not m:
            self.model_info.setText("")
            return
        self.model_info.setText(
            f"<b>{m['label']}</b> &nbsp;·&nbsp; téléchargement ~{m['size_mb']} Mo "
            f"&nbsp;·&nbsp; VRAM ~{m['vram_mb']} Mo<br>"
            f"<span style='color:#6B7080'>{m['desc']}</span>"
        )

    def _on_apply_model(self):
        mid = self.model_combo.currentData()
        self.cfg["model"]["name"] = mid
        self.cfg["model"]["device"] = self.device_combo.currentData()
        # Le compute_type optimal est déduit automatiquement du matériel au
        # chargement (int8 sur CPU, float16 sur GPU) : on le laisse en « auto ».
        self.cfg["model"]["compute_type"] = "auto"
        config.save(self.cfg)
        self.apply_btn.setEnabled(False)
        self.progress.show()
        self.progress_label.setText("Préparation…")
        self.model_change_requested.emit(mid)

    def _save_lang(self):
        self.cfg["model"]["language"] = self.lang_combo.currentData()
        config.save(self.cfg)
        self.config_changed.emit()

    # callbacks pilotés par App
    def on_model_progress(self, msg: str):
        self.progress_label.setText(msg)

    def on_model_loaded(self):
        self.progress.hide()
        self.progress_label.setText("Modèle actif")
        self.apply_btn.setEnabled(True)

    def on_model_failed(self, err: str):
        self.progress.hide()
        self.progress_label.setText(f"Échec : {err}")
        self.apply_btn.setEnabled(True)

        low = err.lower()
        looks_gpu = any(k in low for k in ("cuda", "cudnn", "cublas", "gpu"))
        if looks_gpu and self.cfg["model"].get("device") != "cpu":
            resp = QMessageBox.question(
                self, "Problème avec le GPU",
                "Le chargement sur la carte graphique a échoué :\n\n"
                f"{err}\n\nVeux-tu réessayer sur le processeur (CPU) ? "
                "C'est plus lent mais ça fonctionne partout.",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
            )
            if resp == QMessageBox.Yes:
                self.cfg["model"]["device"] = "cpu"
                self.cfg["model"]["compute_type"] = "auto"
                i = self.device_combo.findData("cpu")
                if i >= 0:
                    self.device_combo.setCurrentIndex(i)
                config.save(self.cfg)
                self.apply_btn.setEnabled(False)
                self.progress.show()
                self.progress_label.setText("Nouvelle tentative sur CPU…")
                self.model_change_requested.emit(self.cfg["model"]["name"])
                return
        QMessageBox.critical(self, "Erreur", f"Chargement du modèle échoué :\n{err}")

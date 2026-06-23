from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton,
    QMessageBox
)

from src import config
from src.ui.components import Card, SectionTitle, hr


class VocabularyPage(QWidget):
    config_changed = Signal()

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("Vocabulary")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel(
            "Liste de mots, noms propres ou expressions que tu utilises souvent. "
            "Whisper s'en sert comme contexte pour mieux les reconnaître et les "
            "orthographier correctement."
        )
        sub.setObjectName("CardSubtitle")
        sub.setWordWrap(True)
        root.addWidget(sub)

        root.addWidget(SectionTitle("Vocabulaire personnalisé"))

        card = Card()
        helper = QLabel(
            "Astuce : sépare les éléments par des virgules ou écris-les dans une "
            "phrase naturelle.<br>"
            "Ex : <i>« Vocabulaire technique : Kubernetes, PostgreSQL, GitOps, "
            "Anthropic, Claude. »</i>"
        )
        helper.setObjectName("CardSubtitle")
        helper.setWordWrap(True)
        card.add(helper)

        self.vocab_edit = QPlainTextEdit()
        self.vocab_edit.setPlaceholderText(
            "Ex : Anthropic, Claude, Wispr Flow, Kubernetes…"
        )
        self.vocab_edit.setMinimumHeight(140)
        self.vocab_edit.setPlainText(cfg["model"].get("initial_prompt", ""))
        self.vocab_edit.textChanged.connect(self._update_counter)
        card.add(self.vocab_edit)

        self.counter = QLabel()
        self.counter.setObjectName("CardSubtitle")
        card.add(self.counter)

        card.add(hr())

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        save_btn = QPushButton("Enregistrer")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)
        card._body.addLayout(btn_row)

        root.addWidget(card)

        info = Card()
        info_lbl = QLabel(
            "ℹ️ Le vocabulaire est appliqué au prochain rechargement du modèle. "
            "Va dans <b>Modes</b> et clique sur « Appliquer ce modèle » pour "
            "l'activer immédiatement."
        )
        info_lbl.setObjectName("CardSubtitle")
        info_lbl.setWordWrap(True)
        info.add(info_lbl)
        root.addWidget(info)

        root.addStretch()
        self._update_counter()

    def _update_counter(self):
        n = len(self.vocab_edit.toPlainText())
        color = "#22C55E" if n <= 200 else "#E0A93A" if n <= 400 else "#DC2626"
        self.counter.setText(
            f"<span style='color:{color}'>{n} caractères</span> "
            f"<span style='color:#9097A3'>· max recommandé 200</span>"
        )

    # Au-delà, l'« initial_prompt » biaise la transcription au lieu de l'aider
    # (et peut dépasser le contexte du modèle). On tronque par sécurité.
    MAX_PROMPT_CHARS = 800

    def _save(self):
        text = self.vocab_edit.toPlainText().strip()
        truncated = False
        if len(text) > self.MAX_PROMPT_CHARS:
            text = text[:self.MAX_PROMPT_CHARS]
            truncated = True
            self.vocab_edit.setPlainText(text)
        self.cfg["model"]["initial_prompt"] = text
        config.save(self.cfg)
        self.config_changed.emit()
        if truncated:
            QMessageBox.warning(
                self, "Vocabulaire raccourci",
                f"Le vocabulaire a été tronqué à {self.MAX_PROMPT_CHARS} caractères : "
                "au-delà, il gêne la transcription au lieu de l'aider.\n\n"
                "Garde une liste concise des mots/noms vraiment importants."
            )
        else:
            QMessageBox.information(
                self, "Sauvegardé",
                "Vocabulaire enregistré. Recharge le modèle dans Modes pour l'activer."
            )

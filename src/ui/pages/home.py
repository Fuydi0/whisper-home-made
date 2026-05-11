from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout

from src import history
from src.ui.components import Card, SectionTitle


class HomePage(QWidget):
    def __init__(self, app_state):
        super().__init__()
        self.app_state = app_state

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("Bienvenue 👋")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel(
            "Maintiens ta hotkey, parle, relâche : ton texte est tapé dans la "
            "fenêtre active. Tout se passe en local sur ta machine."
        )
        sub.setWordWrap(True)
        sub.setObjectName("CardSubtitle")
        root.addWidget(sub)

        # Stats
        root.addWidget(SectionTitle("Statistiques"))
        stats = QGridLayout()
        stats.setSpacing(14)
        self._stat_cards = []
        self._add_stat(stats, 0, 0, "Transcriptions", "—")
        self._add_stat(stats, 0, 1, "Mots dictés", "—")
        self._add_stat(stats, 0, 2, "Modèle actif", "—")
        root.addLayout(stats)

        # Last
        root.addWidget(SectionTitle("Dernière transcription"))
        self.last_card = Card()
        self.last_label = QLabel("Aucune transcription encore. Maintiens la hotkey pour commencer.")
        self.last_label.setWordWrap(True)
        self.last_label.setStyleSheet("color: #15171C; font-size: 13px;")
        self.last_card.add(self.last_label)
        root.addWidget(self.last_card)

        root.addStretch()

        self.refresh()

    def _add_stat(self, grid, row, col, label, value):
        card = Card()
        v = QVBoxLayout()
        v.setSpacing(6)
        l = QLabel(label.upper())
        l.setObjectName("SectionTitle")
        n = QLabel(value)
        n.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        n.setStyleSheet("background: transparent;")
        v.addWidget(l)
        v.addWidget(n)
        card.add_layout = card._body  # noqa
        card._body.addLayout(v)
        grid.addWidget(card, row, col)
        self._stat_cards.append(n)

    def refresh(self):
        entries = history.read(limit=1000)
        n_count = len(entries)
        words = sum(len(e.get("text", "").split()) for e in entries)
        model = (self.app_state.get("model") or "—") if isinstance(self.app_state, dict) else "—"
        self._stat_cards[0].setText(str(n_count))
        self._stat_cards[1].setText(str(words))
        self._stat_cards[2].setText(model)
        if entries:
            last = entries[0]
            txt = last.get("text", "")
            preview = txt if len(txt) <= 240 else txt[:237] + "…"
            self.last_label.setText(preview)

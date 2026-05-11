from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QApplication, QMessageBox, QLineEdit
)

from src import history
from src.ui.components import Card, SectionTitle


class HistoryPage(QWidget):
    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("History")
        title.setFont(QFont("Segoe UI", 22, QFont.DemiBold))
        root.addWidget(title)

        sub = QLabel("Toutes tes transcriptions, recopiables en un clic.")
        sub.setObjectName("CardSubtitle")
        root.addWidget(sub)

        root.addWidget(SectionTitle("Historique"))

        # Barre de recherche
        self.search = QLineEdit()
        self.search.setPlaceholderText("Rechercher dans l'historique…")
        self.search.textChanged.connect(self._on_search)
        root.addWidget(self.search)

        card = Card()
        self.list_widget = QListWidget()
        self.list_widget.setMinimumHeight(360)
        self.list_widget.itemDoubleClicked.connect(self._copy_selected)
        card.add(self.list_widget)
        root.addWidget(card)

        row = QHBoxLayout()
        refresh_btn = QPushButton("Rafraîchir")
        refresh_btn.clicked.connect(self.refresh)
        copy_btn = QPushButton("Copier la sélection")
        copy_btn.setObjectName("PrimaryButton")
        copy_btn.clicked.connect(self._copy_selected)
        clear_btn = QPushButton("Vider l'historique")
        clear_btn.clicked.connect(self._clear)
        row.addWidget(refresh_btn)
        row.addWidget(copy_btn)
        row.addStretch()
        row.addWidget(clear_btn)
        root.addLayout(row)

        self.refresh()

    def refresh(self):
        self._all_entries = history.read(limit=self.cfg["runtime"].get("history_max", 50))
        self._render(self._filter())

    def _filter(self):
        q = self.search.text().strip().lower() if hasattr(self, "search") else ""
        if not q:
            return self._all_entries
        return [e for e in self._all_entries if q in e.get("text", "").lower()
                or q in e.get("model", "").lower()]

    def _render(self, entries):
        self.list_widget.clear()
        if not entries:
            txt = "Aucun résultat" if (hasattr(self, "search") and self.search.text())\
                  else "Aucune transcription pour l'instant."
            item = QListWidgetItem(txt)
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            self.list_widget.addItem(item)
            return
        for e in entries:
            ts = e.get("ts", 0)
            when = datetime.fromtimestamp(ts).strftime("%d/%m %H:%M")
            text = e.get("text", "")
            preview = text if len(text) <= 110 else text[:107] + "…"
            label = f"{when}   ·   {e.get('model', '?')}   ·   {preview}"
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, text)
            self.list_widget.addItem(item)

    def _on_search(self, _txt: str):
        if hasattr(self, "_all_entries"):
            self._render(self._filter())

    def _copy_selected(self, *_):
        item = self.list_widget.currentItem()
        if not item or not item.data(Qt.UserRole):
            return
        QApplication.clipboard().setText(item.data(Qt.UserRole))

    def _clear(self):
        if QMessageBox.question(self, "Vider", "Effacer tout l'historique ?") \
                == QMessageBox.Yes:
            history.clear()
            self.refresh()

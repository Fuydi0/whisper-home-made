"""Fenêtre principale type SuperWhisper :
sidebar à gauche + stack de pages à droite."""

from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QIcon, QPainter, QColor, QPixmap
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QFrame,
    QStackedWidget, QButtonGroup, QSizePolicy, QScrollArea
)

from src.ui import theme
from src.ui.components import SidebarItem, glyph_home, glyph_modes, glyph_vocab, \
    glyph_config, glyph_sound, glyph_history
from src.ui.pages.home import HomePage
from src.ui.pages.modes import ModesPage
from src.ui.pages.vocabulary import VocabularyPage
from src.ui.pages.configuration import ConfigurationPage
from src.ui.pages.sound import SoundPage
from src.ui.pages.history import HistoryPage


class SettingsWindow(QWidget):
    model_change_requested = Signal(str)
    config_changed = Signal()

    def __init__(self, cfg: dict, app_state: dict | None = None):
        super().__init__()
        self.cfg = cfg
        self.app_state = app_state if app_state is not None else {}
        self.setWindowTitle("Whisper Home Made")
        self.resize(960, 640)
        self.setMinimumSize(820, 540)
        theme.apply(self)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_sidebar(), stretch=0)
        outer.addWidget(self._build_content(), stretch=1)

        # Connexions inter-pages
        self.modes_page.model_change_requested.connect(self.model_change_requested)
        self.modes_page.config_changed.connect(self.config_changed)
        self.vocab_page.config_changed.connect(self.config_changed)
        self.config_page.config_changed.connect(self.config_changed)
        self.sound_page.config_changed.connect(self.config_changed)

        self._select_page(0)

    # ---------- Sidebar ----------
    def _build_sidebar(self) -> QFrame:
        side = QFrame()
        side.setObjectName("Sidebar")
        side.setFixedWidth(220)

        v = QVBoxLayout(side)
        v.setContentsMargins(14, 18, 14, 14)
        v.setSpacing(4)

        # Logo / title de l'app
        brand = QLabel("Whisper")
        brand.setStyleSheet("color: #15171C; font-size: 16px; font-weight: 700; "
                            "background: transparent; padding: 0 6px 12px 6px;")
        v.addWidget(brand)

        items = [
            ("Home", glyph_home, theme.COL_ACCENT_HOME),
            ("Modes", glyph_modes, theme.COL_ACCENT_MODES),
            ("Vocabulary", glyph_vocab, theme.COL_ACCENT_VOCAB),
            ("Configuration", glyph_config, theme.COL_ACCENT_CONFIG),
            ("Sound", glyph_sound, theme.COL_ACCENT_SOUND),
            ("History", glyph_history, theme.COL_ACCENT_HISTORY),
        ]
        self._buttons: list[SidebarItem] = []
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for i, (label, glyph, accent) in enumerate(items):
            btn = SidebarItem(label, glyph, accent)
            btn.clicked.connect(lambda _=False, idx=i: self._select_page(idx))
            v.addWidget(btn)
            self._buttons.append(btn)
            self._group.addButton(btn, i)

        v.addStretch()

        self.footer = QLabel("Local · 100% hors-ligne")
        self.footer.setObjectName("SidebarFooter")
        self.footer.setAlignment(Qt.AlignCenter)
        v.addWidget(self.footer)

        brand_btn = QPushButton("Whisper Home Made")
        brand_btn.setObjectName("SidebarBrand")
        brand_btn.setEnabled(False)
        v.addWidget(brand_btn)

        return side

    # ---------- Content ----------
    def _build_content(self) -> QWidget:
        wrap = QFrame()
        wrap.setStyleSheet(f"background-color: {theme.COL_BG_APP};")
        outer = QVBoxLayout(wrap)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background-color: {theme.COL_BG_APP};")

        self.home_page = HomePage(self.app_state)
        self.modes_page = ModesPage(self.cfg)
        self.vocab_page = VocabularyPage(self.cfg)
        self.config_page = ConfigurationPage(self.cfg)
        self.sound_page = SoundPage(self.cfg)
        self.history_page = HistoryPage(self.cfg)

        for page in [self.home_page, self.modes_page, self.vocab_page,
                     self.config_page, self.sound_page, self.history_page]:
            scroll = QScrollArea()
            scroll.setWidget(page)
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setStyleSheet(f"background-color: {theme.COL_BG_APP};")
            self.stack.addWidget(scroll)

        outer.addWidget(self.stack)
        return wrap

    def _select_page(self, idx: int):
        self.stack.setCurrentIndex(idx)
        if 0 <= idx < len(self._buttons):
            self._buttons[idx].setChecked(True)
        # Refresh page-specific state
        if idx == 0:
            self.home_page.refresh()
        elif idx == 5:
            self.history_page.refresh()

    # ---------- API consommée par App ----------
    def refresh_history(self):
        self.history_page.refresh()
        self.home_page.refresh()

    def on_model_progress(self, msg: str):
        self.modes_page.on_model_progress(msg)

    def on_model_loaded(self):
        self.modes_page.on_model_loaded()

    def on_model_failed(self, err: str):
        self.modes_page.on_model_failed(err)

    def update_app_state(self, state: dict):
        self.app_state.update(state)
        self.home_page.app_state = self.app_state
        self.home_page.refresh()

    def set_device_label(self, device: str):
        """Met à jour le pied de sidebar avec le matériel réellement utilisé."""
        if device == "cuda":
            self.footer.setText("Local · GPU NVIDIA")
        else:
            self.footer.setText("Local · Processeur (CPU)")

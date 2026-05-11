"""Composants UI réutilisables, style SuperWhisper light."""

from PySide6.QtCore import Qt, QSize, QRectF, QPointF, Signal
from PySide6.QtGui import (
    QPainter, QColor, QPainterPath, QPen, QBrush, QIcon, QPixmap, QFont,
    QKeyEvent, QKeySequence
)
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget,
    QGraphicsDropShadowEffect, QSizePolicy
)

from src.ui import theme


def hr() -> QFrame:
    """Ligne fine de séparation entre rangées d'une carte."""
    f = QFrame()
    f.setObjectName("RowDivider")
    f.setFrameShape(QFrame.NoFrame)
    f.setFixedHeight(1)
    return f


class Card(QFrame):
    """Carte arrondie blanche avec marges intérieures et titre/description optionnels."""

    def __init__(self, title: str = "", subtitle: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.setFrameShape(QFrame.NoFrame)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._body = QVBoxLayout()
        self._body.setContentsMargins(20, 18, 20, 18)
        self._body.setSpacing(12)

        if title:
            t = QLabel(title)
            t.setObjectName("CardTitle")
            self._body.addWidget(t)
        if subtitle:
            s = QLabel(subtitle)
            s.setObjectName("CardSubtitle")
            s.setWordWrap(True)
            self._body.addWidget(s)

        outer.addLayout(self._body)

        # Ombre douce
        eff = QGraphicsDropShadowEffect(self)
        eff.setBlurRadius(20)
        eff.setOffset(0, 2)
        eff.setColor(QColor(0, 0, 0, 14))
        self.setGraphicsEffect(eff)

    def add(self, widget: QWidget):
        self._body.addWidget(widget)

    def add_row(self, label: str, control: QWidget, help_text: str = ""):
        """Ajoute une rangée label gauche / control droite, avec divider auto."""
        if self._body.count() > self._initial_extras():
            self._body.addWidget(hr())
        row = SettingRow(label, control, help_text)
        self._body.addWidget(row)

    def _initial_extras(self) -> int:
        # Combien d'éléments y avait-il avant les rows (titre/sous-titre)
        return sum(
            1 for i in range(self._body.count())
            if isinstance(self._body.itemAt(i).widget(), QLabel)
            and self._body.itemAt(i).widget().objectName() in ("CardTitle", "CardSubtitle")
        )


class SettingRow(QWidget):
    """Une rangée : label gras + (optionnel) help text + control aligné à droite."""

    def __init__(self, label: str, control: QWidget, help_text: str = "", parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 6, 0, 6)
        lay.setSpacing(16)

        # Bloc gauche (label + help)
        left = QVBoxLayout()
        left.setSpacing(2)
        l = QLabel(label)
        l.setObjectName("RowLabel")
        left.addWidget(l)
        if help_text:
            h = QLabel(help_text)
            h.setObjectName("RowHelp")
            h.setWordWrap(True)
            left.addWidget(h)
        lay.addLayout(left, stretch=1)

        # Control
        if control is not None:
            control.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Preferred)
            lay.addWidget(control, alignment=Qt.AlignRight | Qt.AlignVCenter)


class SidebarItem(QPushButton):
    """Bouton sidebar avec icône peinte + label."""

    def __init__(self, label: str, icon_painter, accent_color: str, parent=None):
        super().__init__(parent)
        self.setObjectName("SidebarItem")
        self.setCheckable(True)
        self.setText("  " + label)
        self.setMinimumHeight(36)
        self.setCursor(Qt.PointingHandCursor)
        self.setIcon(_make_rounded_icon(icon_painter, accent_color))
        self.setIconSize(QSize(22, 22))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


def _make_rounded_icon(painter_fn, accent_hex: str, size: int = 28) -> QIcon:
    """Crée une icône carrée arrondie type SuperWhisper : fond pastel coloré
    + glyphe blanc dessiné par painter_fn(QPainter, QRectF, QColor)."""
    pm = QPixmap(size * 2, size * 2)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    rect = QRectF(0, 0, size * 2, size * 2)

    # Fond arrondi avec teinte
    accent = QColor(accent_hex)
    p.setBrush(accent)
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(rect, size * 0.55, size * 0.55)

    # Glyphe blanc
    inner = rect.adjusted(size * 0.5, size * 0.5, -size * 0.5, -size * 0.5)
    p.setBrush(QColor("white"))
    p.setPen(QPen(QColor("white"), size * 0.18, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter_fn(p, inner, QColor("white"))
    p.end()
    return QIcon(pm)


# ============ Glyphs (dessinés au pinceau) ============

def glyph_home(p: QPainter, r: QRectF, c: QColor):
    p.setBrush(c)
    p.setPen(QPen(c, max(1.0, r.width() * 0.2), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    path = QPainterPath()
    cx = r.center().x()
    top = QPointF(cx, r.top())
    path.moveTo(top)
    path.lineTo(QPointF(r.right(), r.center().y()))
    path.lineTo(QPointF(r.right() - r.width() * 0.1, r.bottom()))
    path.lineTo(QPointF(r.left() + r.width() * 0.1, r.bottom()))
    path.lineTo(QPointF(r.left(), r.center().y()))
    path.closeSubpath()
    p.drawPath(path)


def glyph_modes(p: QPainter, r: QRectF, c: QColor):
    # Plus (+) — symbole simple pour "ajouter / mode"
    p.setPen(QPen(c, max(1.5, r.width() * 0.25), Qt.SolidLine, Qt.RoundCap))
    cx, cy = r.center().x(), r.center().y()
    p.drawLine(QPointF(cx, r.top()), QPointF(cx, r.bottom()))
    p.drawLine(QPointF(r.left(), cy), QPointF(r.right(), cy))


def glyph_vocab(p: QPainter, r: QRectF, c: QColor):
    # Livre stylisé : rectangle arrondi + traits horizontaux
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(c, max(1.2, r.width() * 0.18), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawRoundedRect(r.adjusted(0, r.height() * 0.05, 0, -r.height() * 0.05),
                      r.width() * 0.12, r.width() * 0.12)
    cx = r.center().x()
    p.drawLine(QPointF(cx, r.top() + r.height() * 0.1),
               QPointF(cx, r.bottom() - r.height() * 0.1))


def glyph_config(p: QPainter, r: QRectF, c: QColor):
    # 3 sliders horizontaux
    p.setPen(QPen(c, max(1.2, r.width() * 0.16), Qt.SolidLine, Qt.RoundCap))
    p.setBrush(c)
    h = r.height()
    for i, frac in enumerate([0.2, 0.5, 0.8]):
        y = r.top() + h * frac
        p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
        knob_x = r.left() + r.width() * (0.7 if i == 0 else 0.3 if i == 1 else 0.6)
        p.drawEllipse(QPointF(knob_x, y), r.width() * 0.12, r.width() * 0.12)


def glyph_sound(p: QPainter, r: QRectF, c: QColor):
    # Haut-parleur stylisé
    p.setBrush(c)
    p.setPen(QPen(c, max(1.2, r.width() * 0.16), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    body = QPainterPath()
    w = r.width()
    h = r.height()
    body.moveTo(r.left(), r.top() + h * 0.35)
    body.lineTo(r.left() + w * 0.35, r.top() + h * 0.35)
    body.lineTo(r.left() + w * 0.6, r.top())
    body.lineTo(r.left() + w * 0.6, r.bottom())
    body.lineTo(r.left() + w * 0.35, r.top() + h * 0.65)
    body.lineTo(r.left(), r.top() + h * 0.65)
    body.closeSubpath()
    p.drawPath(body)
    # Ondes
    p.setBrush(Qt.NoBrush)
    cx = r.left() + w * 0.7
    cy = r.center().y()
    p.drawArc(int(cx - w * 0.15), int(cy - h * 0.25), int(w * 0.3), int(h * 0.5),
              -45 * 16, 90 * 16)
    p.drawArc(int(cx - w * 0.05), int(cy - h * 0.4), int(w * 0.4), int(h * 0.8),
              -45 * 16, 90 * 16)


def glyph_history(p: QPainter, r: QRectF, c: QColor):
    # Horloge
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(c, max(1.2, r.width() * 0.16), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawEllipse(r)
    cx = r.center().x()
    cy = r.center().y()
    p.drawLine(QPointF(cx, cy), QPointF(cx, r.top() + r.height() * 0.25))
    p.drawLine(QPointF(cx, cy), QPointF(r.left() + r.width() * 0.72, cy))


# ============ Section title ============
class SectionTitle(QLabel):
    """Petit titre 'SECTION' tout en majuscules au-dessus d'un groupe de cards."""
    def __init__(self, text: str, parent=None):
        super().__init__(text.upper(), parent)
        self.setObjectName("SectionTitle")


# ============ Key capture button ============
class KeyCaptureButton(QPushButton):
    """Bouton qui, au clic, écoute la prochaine touche pressée et stocke sa valeur.

    La valeur retournée correspond aux noms acceptés par pynput :
    - 'f1'..'f12'
    - 'esc', 'space', 'tab', 'enter'
    - lettre simple en minuscule pour les touches alphabétiques
    - 'ctrl+space' etc. pour les combos (modificateurs + touche principale)
    """

    key_changed = Signal(str)  # nouvelle valeur (format pynput)

    def __init__(self, value: str = "", parent=None):
        super().__init__(parent)
        self._value = value or ""
        self._capturing = False
        self.setMinimumWidth(140)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(self._enter_capture)
        self._refresh_label()

    def value(self) -> str:
        return self._value

    def setValue(self, v: str):
        self._value = v or ""
        self._refresh_label()

    def _refresh_label(self):
        if self._capturing:
            self.setText("Appuie sur une touche…")
            self.setStyleSheet(
                "background-color: #FFF7E5; "
                "border: 1px dashed #E0A93A; "
                "color: #B57A00; font-style: italic;"
            )
        else:
            label = self._pretty(self._value) if self._value else "Aucune"
            self.setText(label)
            self.setStyleSheet("")  # reset, fallback sur QSS global

    @staticmethod
    def _pretty(name: str) -> str:
        n = name.lower()
        if "+" in n:
            return " + ".join(KeyCaptureButton._pretty(p) for p in n.split("+"))
        table = {
            "ctrl": "Ctrl", "alt": "Alt", "shift": "Shift", "win": "Win",
            "space": "Space", "enter": "Enter", "esc": "Esc", "tab": "Tab",
            "delete": "Del", "del": "Del",
        }
        if n in table:
            return table[n]
        if n.startswith("f") and n[1:].isdigit():
            return n.upper()
        return n.upper() if len(n) == 1 else n.capitalize()

    def _enter_capture(self):
        self._capturing = True
        self._refresh_label()
        self.setFocus()
        self.grabKeyboard()

    def _exit_capture(self):
        self._capturing = False
        try:
            self.releaseKeyboard()
        except Exception:
            pass
        self._refresh_label()

    def keyPressEvent(self, event: QKeyEvent):
        if not self._capturing:
            return super().keyPressEvent(event)
        key = event.key()
        # Annulation
        if key == Qt.Key_Escape and not event.modifiers():
            self._exit_capture()
            return
        # Ignorer un appui pur sur un modificateur (on attend la touche principale)
        if key in (Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_Meta):
            return

        parts = []
        m = event.modifiers()
        if m & Qt.ControlModifier:
            parts.append("ctrl")
        if m & Qt.AltModifier:
            parts.append("alt")
        if m & Qt.ShiftModifier:
            parts.append("shift")
        # Touche principale
        main = self._qt_key_to_name(key, event.text())
        if not main:
            return
        parts.append(main)
        new_value = "+".join(parts)
        self._value = new_value
        self._exit_capture()
        self.key_changed.emit(new_value)

    def focusOutEvent(self, event):
        if self._capturing:
            self._exit_capture()
        super().focusOutEvent(event)

    @staticmethod
    def _qt_key_to_name(key: int, text: str) -> str:
        # F1-F35
        if Qt.Key_F1 <= key <= Qt.Key_F35:
            return f"f{key - Qt.Key_F1 + 1}"
        specials = {
            Qt.Key_Space: "space",
            Qt.Key_Return: "enter",
            Qt.Key_Enter: "enter",
            Qt.Key_Tab: "tab",
            Qt.Key_Delete: "delete",
            Qt.Key_Backspace: "backspace",
            Qt.Key_Insert: "insert",
            Qt.Key_Home: "home",
            Qt.Key_End: "end",
            Qt.Key_PageUp: "page_up",
            Qt.Key_PageDown: "page_down",
            Qt.Key_Up: "up",
            Qt.Key_Down: "down",
            Qt.Key_Left: "left",
            Qt.Key_Right: "right",
        }
        if key in specials:
            return specials[key]
        # Lettre / chiffre via le texte de l'event
        if text and text.isprintable() and len(text.strip()) == 1:
            return text.lower()
        return ""

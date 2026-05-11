"""Overlay flottant style SuperWhisper.

Pilule blanche/gris clair avec :
- en haut : waveform fine plein largeur
- en bas : icône micro + mode à gauche, raccourcis à droite
- transitions fade + slide depuis le bas
- 3 états : recording / transcribing / hidden
"""

import math

from PySide6.QtCore import (
    Qt, QTimer, QRectF, QPropertyAnimation, QEasingCurve, QPoint
)
from PySide6.QtGui import (
    QPainter, QColor, QPen, QFont, QGuiApplication, QPainterPath, QFontMetrics
)
from PySide6.QtWidgets import QWidget, QGraphicsOpacityEffect


def _pretty_key(name: str) -> str:
    n = name.strip().lower()
    table = {
        "ctrl": "Ctrl", "control": "Ctrl",
        "alt": "Alt", "shift": "Shift", "win": "Win", "cmd": "Win",
        "space": "Space", "enter": "Enter", "return": "Enter",
        "esc": "Esc", "escape": "Esc", "tab": "Tab",
        "delete": "Del", "del": "Del",
    }
    if n in table:
        return table[n]
    if n.startswith("f") and n[1:].isdigit():
        return n.upper()
    return n.upper() if len(n) == 1 else n.capitalize()


class Overlay(QWidget):
    STATE_IDLE = "idle"
    STATE_RECORDING = "recording"
    STATE_TRANSCRIBING = "transcribing"

    # Géométrie
    WIDTH = 520
    HEIGHT = 86
    BAR_COUNT = 140
    MARGIN_BOTTOM = 70
    PAD_X = 28  # padding horizontal du contenu

    # Palette (calquée sur le screenshot SuperWhisper)
    COL_BG = QColor(238, 240, 243, 252)          # gris très clair
    COL_BG_INNER = QColor(248, 249, 251, 252)    # zone basse à peine plus claire
    COL_SHADOW = QColor(0, 0, 0, 28)
    COL_BORDER = QColor(0, 0, 0, 18)
    COL_WAVE = QColor(58, 61, 68)
    COL_WAVE_IDLE = QColor(58, 61, 68, 90)
    COL_TEXT = QColor(34, 36, 42)
    COL_TEXT_DIM = QColor(110, 114, 124)
    COL_KEY_BG = QColor(255, 255, 255)
    COL_KEY_BORDER = QColor(0, 0, 0, 35)
    COL_KEY_TEXT = QColor(34, 36, 42)
    COL_DIVIDER = QColor(0, 0, 0, 14)

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
            | Qt.WindowDoesNotAcceptFocus
            | Qt.NoDropShadowWindowHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

        # On ajoute du padding pour que l'ombre du widget tienne dans le bitmap
        self._pad = 18
        self.resize(self.WIDTH + self._pad * 2, self.HEIGHT + self._pad * 2)

        self._state = self.STATE_IDLE
        self._levels: list[float] = [0.0] * self.BAR_COUNT
        self._idle_phase = 0.0
        self._spinner_phase = 0.0

        # Hotkeys dynamiques
        self._record_keys: list[str] = ["F8"]
        self._cancel_keys: list[str] = ["Esc"]
        self._mode_label: str = "Voice to text"
        self._streaming_text: str = ""

        self._opacity_effect = QGraphicsOpacityEffect(self)
        self._opacity_effect.setOpacity(0.0)
        self.setGraphicsEffect(self._opacity_effect)

        self._fade = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._fade.setDuration(180)
        self._fade.setEasingCurve(QEasingCurve.OutCubic)

        self._slide = QPropertyAnimation(self, b"pos", self)
        self._slide.setDuration(240)
        self._slide.setEasingCurve(QEasingCurve.OutCubic)

        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(33)
        self._anim_timer.timeout.connect(self._tick)

        self._screen_resting_pos = QPoint(0, 0)
        self._screen_hidden_pos = QPoint(0, 0)
        self._compute_positions()

    # ---------- Position / animation ----------
    def _compute_positions(self):
        screen = QGuiApplication.primaryScreen().availableGeometry()
        x = screen.center().x() - self.width() // 2
        y_rest = screen.bottom() - self.height() - self.MARGIN_BOTTOM
        y_hidden = screen.bottom() + 10
        self._screen_resting_pos = QPoint(x, y_rest)
        self._screen_hidden_pos = QPoint(x, y_hidden)

    def show_recording(self):
        self._compute_positions()
        self._state = self.STATE_RECORDING
        self._levels = [0.0] * self.BAR_COUNT
        self._animate_in()

    def show_transcribing(self):
        self._state = self.STATE_TRANSCRIBING
        self._streaming_text = ""
        self.update()

    def set_streaming_text(self, text: str):
        self._streaming_text = text or ""
        if self._state != self.STATE_TRANSCRIBING:
            self._state = self.STATE_TRANSCRIBING
        self.update()

    def hide_overlay(self):
        self._animate_out()

    def push_level(self, level: float):
        lv = max(0.0, min(1.0, level))
        self._levels.pop(0)
        self._levels.append(lv)

    def set_hotkey(self, hotkey: str):
        parts = [_pretty_key(p) for p in hotkey.split("+") if p]
        self._record_keys = parts or ["F8"]

    def set_cancel_key(self, key: str):
        self._cancel_keys = [_pretty_key(key)] if key else ["Esc"]

    def set_mode_label(self, label: str):
        self._mode_label = label
        self.update()

    def _animate_in(self):
        self.move(self._screen_hidden_pos)
        self._opacity_effect.setOpacity(0.0)
        self.show()
        self._anim_timer.start()
        self._fade.stop()
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.start()
        self._slide.stop()
        self._slide.setStartValue(self._screen_hidden_pos)
        self._slide.setEndValue(self._screen_resting_pos)
        self._slide.start()
        self.update()

    def _animate_out(self):
        self._fade.stop()
        self._fade.setStartValue(self._opacity_effect.opacity())
        self._fade.setEndValue(0.0)
        self._fade.start()
        self._slide.stop()
        self._slide.setStartValue(self.pos())
        self._slide.setEndValue(self._screen_hidden_pos)
        self._slide.start()
        try:
            self._slide.finished.connect(self._after_hidden, Qt.UniqueConnection)
        except Exception:
            pass

    def _after_hidden(self):
        try:
            self._slide.finished.disconnect(self._after_hidden)
        except Exception:
            pass
        if self._opacity_effect.opacity() < 0.05:
            self._anim_timer.stop()
            self._state = self.STATE_IDLE
            self.hide()

    def _tick(self):
        self._idle_phase = (self._idle_phase + 0.06) % (2 * math.pi)
        self._spinner_phase = (self._spinner_phase + 0.18) % (2 * math.pi)
        # decay doux pour fluidité visuelle entre les pushes
        self._levels = [lv * 0.9 for lv in self._levels[:-1]] + [self._levels[-1]]
        self.update()

    # ---------- Painting ----------
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        # rect "pilule" à l'intérieur du widget (avec padding pour ombre)
        pill = QRectF(self._pad, self._pad, self.WIDTH, self.HEIGHT)
        radius = self.HEIGHT / 2

        # Ombre douce (multi-pass)
        for i, alpha in enumerate([10, 14, 22]):
            offset = (3 - i) * 1.5
            shadow_rect = pill.adjusted(-offset, -offset, offset, offset + 4)
            color = QColor(0, 0, 0, alpha)
            p.setPen(Qt.NoPen)
            p.setBrush(color)
            p.drawRoundedRect(shadow_rect, radius + offset, radius + offset)

        # Fond pilule clair uniforme (avec subtile distinction de zone basse)
        clip = QPainterPath()
        clip.addRoundedRect(pill, radius, radius)
        p.setClipPath(clip)

        # Couche de base
        p.fillRect(pill, self.COL_BG)

        # Bande basse très subtile (delta minime)
        wave_h = int(self.HEIGHT * 0.62)
        bottom_rect = QRectF(pill.left(), pill.top() + wave_h,
                             pill.width(), self.HEIGHT - wave_h)
        p.fillRect(bottom_rect, self.COL_BG_INNER)

        # Très fin séparateur (1 px) entre zones, presque invisible
        p.setPen(QPen(self.COL_DIVIDER, 1))
        p.drawLine(int(pill.left() + radius * 0.3),
                   int(pill.top() + wave_h),
                   int(pill.right() - radius * 0.3),
                   int(pill.top() + wave_h))

        # Bordure pilule
        p.setClipping(False)
        p.setPen(QPen(self.COL_BORDER, 1))
        p.setBrush(Qt.NoBrush)
        p.drawPath(clip)
        p.setClipPath(clip)

        # Contenu
        if self._state == self.STATE_TRANSCRIBING:
            if self._streaming_text:
                self._draw_streaming_text(p, pill, wave_h)
            else:
                self._draw_waveform(p, pill, top_pad=14, bottom=int(pill.top() + wave_h - 6))
            self._draw_info_transcribing(p, pill, wave_h)
        else:
            self._draw_waveform(p, pill, top_pad=14, bottom=int(pill.top() + wave_h - 6))
            self._draw_info_recording(p, pill, wave_h)

    # ---------- Streaming text ----------
    def _draw_streaming_text(self, p: QPainter, pill: QRectF, wave_h: int):
        left = pill.left() + self.PAD_X
        right = pill.right() - self.PAD_X
        top = pill.top() + 12
        bottom = pill.top() + wave_h - 6
        rect = QRectF(left, top, right - left, bottom - top)

        font = QFont("Segoe UI", 11)
        p.setFont(font)
        fm = QFontMetrics(font)

        text = self._streaming_text
        # Si trop long, garder les derniers caractères avec ellipsis à gauche
        max_w = rect.width()
        if fm.horizontalAdvance(text) > max_w:
            ell = "… "
            ell_w = fm.horizontalAdvance(ell)
            # Trouve combien de caractères depuis la fin tiennent dans (max_w - ell_w)
            avail = max_w - ell_w
            i = len(text)
            while i > 0 and fm.horizontalAdvance(text[-(len(text) - i + 1):]) <= avail:
                i -= 1
            text = ell + text[i:]
        p.setPen(self.COL_TEXT)
        p.drawText(rect, Qt.AlignVCenter | Qt.AlignLeft, text)

    # ---------- Waveform ----------
    def _draw_waveform(self, p: QPainter, pill: QRectF, top_pad: int, bottom: int):
        left = pill.left() + self.PAD_X
        right = pill.right() - self.PAD_X
        usable_w = right - left
        n = len(self._levels)
        bar_w = max(1.0, usable_w / n * 0.45)
        gap = usable_w / n - bar_w
        center_y = (pill.top() + top_pad + bottom) / 2
        max_h = bottom - (pill.top() + top_pad)

        p.setPen(Qt.NoPen)
        for i, lv in enumerate(self._levels):
            # ondulation idle minuscule pour donner vie
            base = 1.2 + 0.5 * abs(math.sin(self._idle_phase + i * 0.22))
            h = max(base, lv * max_h * 0.92)
            x = left + i * (bar_w + gap)
            color = self.COL_WAVE if lv > 0.04 else self.COL_WAVE_IDLE
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x, center_y - h / 2, bar_w, h),
                              bar_w / 2, bar_w / 2)

    # ---------- Info bar (recording) ----------
    def _draw_info_recording(self, p: QPainter, pill: QRectF, wave_h: int):
        info_top = pill.top() + wave_h
        info_bottom = pill.bottom()
        cy = (info_top + info_bottom) / 2

        # Icône micro outlined à gauche
        mic_left = pill.left() + self.PAD_X
        self._draw_mic_icon(p, mic_left, cy - 8, 14)

        # Label "Voice to text"
        font_label = QFont("Segoe UI", 10)
        p.setFont(font_label)
        fm = QFontMetrics(font_label)
        label_x = mic_left + 22
        p.setPen(self.COL_TEXT)
        p.drawText(int(label_x), int(info_top), 240, int(info_bottom - info_top),
                   Qt.AlignLeft | Qt.AlignVCenter, self._mode_label)

        # Raccourcis à droite
        right_anchor = pill.right() - self.PAD_X
        self._draw_shortcuts(
            p, right_anchor, info_top, info_bottom,
            blocks=[("Stop", self._record_keys), ("Cancel", self._cancel_keys)]
        )

    def _draw_info_transcribing(self, p: QPainter, pill: QRectF, wave_h: int):
        info_top = pill.top() + wave_h
        info_bottom = pill.bottom()
        cy = (info_top + info_bottom) / 2

        # Label gauche "Transcribing"
        p.setFont(QFont("Segoe UI", 10))
        p.setPen(self.COL_TEXT)
        p.drawText(int(pill.left() + self.PAD_X), int(info_top), 240,
                   int(info_bottom - info_top), Qt.AlignLeft | Qt.AlignVCenter,
                   "Transcribing")

        # 3 points pulsants à droite
        right = pill.right() - self.PAD_X
        for i in range(3):
            phase = self._spinner_phase - i * 0.55
            scale = 0.45 + 0.55 * max(0, math.sin(phase))
            r = 2.0 + scale * 2.2
            cx = right - 6 - i * 11
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(60, 64, 72, int(140 + scale * 115)))
            p.drawEllipse(QRectF(cx - r, cy - r, r * 2, r * 2))

    # ---------- Helpers : icône micro outlined ----------
    def _draw_mic_icon(self, p: QPainter, x: float, y: float, size: float):
        """Micro stylisé outlined, ~size×size+stand."""
        p.setPen(QPen(self.COL_TEXT, 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(Qt.NoBrush)
        # Capsule (corps)
        cap_w = size * 0.55
        cap_h = size * 0.85
        cap_x = x + (size - cap_w) / 2
        cap_y = y
        p.drawRoundedRect(QRectF(cap_x, cap_y, cap_w, cap_h), cap_w / 2, cap_w / 2)
        # Arc support
        arc_w = size * 0.95
        arc_h = size * 0.95
        arc_x = x + (size - arc_w) / 2
        arc_y = y + size * 0.45
        p.drawArc(int(arc_x), int(arc_y), int(arc_w), int(arc_h), 200 * 16, 140 * 16)
        # Tige + base
        stand_x = x + size / 2
        p.drawLine(int(stand_x), int(y + size * 1.05),
                   int(stand_x), int(y + size * 1.3))
        p.drawLine(int(x + size * 0.25), int(y + size * 1.3),
                   int(x + size * 0.75), int(y + size * 1.3))

    # ---------- Helpers : raccourcis ----------
    def _draw_shortcuts(self, p: QPainter, right_anchor: float,
                        top: float, bottom: float,
                        blocks: list[tuple[str, list[str]]]):
        font_label = QFont("Segoe UI", 10)
        font_key = QFont("Segoe UI", 9, QFont.Medium)
        fm_label = QFontMetrics(font_label)
        fm_key = QFontMetrics(font_key)

        cy = (top + bottom) / 2
        x = right_anchor
        # Dessin de droite à gauche
        for label, keys in reversed(blocks):
            # touches (de droite à gauche)
            for key in reversed(keys):
                kw = fm_key.horizontalAdvance(key) + 14
                kh = 20
                kx = x - kw
                ky = cy - kh / 2
                p.setPen(QPen(self.COL_KEY_BORDER, 1))
                p.setBrush(self.COL_KEY_BG)
                p.drawRoundedRect(QRectF(kx, ky, kw, kh), 5, 5)
                p.setFont(font_key)
                p.setPen(self.COL_KEY_TEXT)
                p.drawText(QRectF(kx, ky, kw, kh), Qt.AlignCenter, key)
                x = kx - 4
            # label avant les touches
            lw = fm_label.horizontalAdvance(label)
            p.setFont(font_label)
            p.setPen(self.COL_TEXT_DIM)
            p.drawText(int(x - lw), int(top), int(lw), int(bottom - top),
                       Qt.AlignVCenter | Qt.AlignRight, label)
            x = x - lw - 16

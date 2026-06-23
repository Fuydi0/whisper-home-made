from PySide6.QtCore import QObject, Signal, Qt, QPointF, QRectF
from PySide6.QtGui import (
    QAction, QIcon, QPixmap, QPainter, QColor, QBrush, QPainterPath, QPen
)
from PySide6.QtWidgets import QSystemTrayIcon, QMenu


def _make_tray_icon(state: str = "ready") -> QIcon:
    """Triangle arrondi noir avec demi-lune (clin d'œil au style minimal)."""
    pm = QPixmap(64, 64)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)

    # Triangle arrondi noir
    path = QPainterPath()
    cx, cy = 32, 36
    size = 26
    pts = [
        QPointF(cx, cy - size),
        QPointF(cx + size * 0.92, cy + size * 0.55),
        QPointF(cx - size * 0.92, cy + size * 0.55),
    ]
    path.moveTo(pts[0])
    path.lineTo(pts[1])
    path.lineTo(pts[2])
    path.closeSubpath()
    # Pour vrais coins arrondis, on simplifie via stroke épais :
    p.setBrush(QColor(15, 15, 18))
    p.setPen(QPen(QColor(15, 15, 18), 8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(path)

    # Demi-lune blanche en bas
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255))
    moon = QPainterPath()
    moon.moveTo(cx - 11, cy + 8)
    moon.cubicTo(cx - 11, cy + 16, cx + 11, cy + 16, cx + 11, cy + 8)
    moon.lineTo(cx - 11, cy + 8)
    p.drawPath(moon)

    # Indicateur d'état (pastille en haut-droite)
    if state == "recording":
        p.setBrush(QColor(232, 64, 64))
        p.setPen(QPen(QColor(255, 255, 255), 2))
        p.drawEllipse(QRectF(42, 8, 18, 18))
    elif state == "processing":
        p.setBrush(QColor(240, 180, 60))
        p.setPen(QPen(QColor(255, 255, 255), 2))
        p.drawEllipse(QRectF(42, 8, 18, 18))

    p.end()
    return QIcon(pm)


class Tray(QObject):
    open_settings = Signal()
    quit_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.icon_idle = _make_tray_icon("ready")
        self.icon_rec = _make_tray_icon("recording")
        self.icon_busy = _make_tray_icon("processing")
        self.tray = QSystemTrayIcon(self.icon_idle)
        self.tray.setToolTip("Whisper Home Made")

        menu = QMenu()
        a_settings = QAction("Paramètres…", menu)
        a_settings.triggered.connect(self.open_settings.emit)
        menu.addAction(a_settings)
        menu.addSeparator()
        a_quit = QAction("Quitter", menu)
        a_quit.triggered.connect(self.quit_requested.emit)
        menu.addAction(a_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_activated)
        self.tray.show()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.open_settings.emit()

    def set_idle(self):
        self.tray.setIcon(self.icon_idle)

    def set_recording(self):
        self.tray.setIcon(self.icon_rec)

    def set_busy(self):
        self.tray.setIcon(self.icon_busy)

    def notify(self, title: str, msg: str):
        self.tray.showMessage(
            title, msg, QSystemTrayIcon.MessageIcon.Information, 2500
        )

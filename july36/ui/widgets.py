"""Small custom controls shared by the windows: a Windows-11 style toggle switch (drop-in for QCheckBox) and a hover-aware icon tile."""
from PyQt6.QtCore import Qt, QRectF, QSize, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QPainter, QColor, QPen, QFontMetrics
from PyQt6.QtWidgets import QCheckBox, QSizePolicy
from .theme import INK_HEX, MUTED_HEX, LINE_HEX
ACCENT_HEX = "#1f5aa6"

class Switch(QCheckBox):
    """A setting row: title (and optional grey description) on the left, a toggle switch on the right, a hairline under it.
    Same API as QCheckBox (setChecked, toggled, isChecked)."""
    def __init__(s, text="", desc="", line=True, parent=None):
        from ..i18n import t as _t
        super().__init__(text, parent); s.desc = _t(desc) if desc else ""; s.line, s._x = line, 0.0
        s.setCursor(Qt.CursorShape.PointingHandCursor); s.setFocusPolicy(Qt.FocusPolicy.StrongFocus); s.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        s.anim = QPropertyAnimation(s, b"pos_x", s); s.anim.setDuration(140); s.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        s.toggled.connect(s._go); s._x = 1.0 if s.isChecked() else 0.0
    def _go(s, on): s.anim.stop(); s.anim.setStartValue(s._x); s.anim.setEndValue(1.0 if on else 0.0); s.anim.start()
    def getx(s): return s._x
    def setx(s, v): s._x = v; s.update()
    pos_x = pyqtProperty(float, getx, setx)
    def setChecked(s, on): super().setChecked(on); s._x = 1.0 if on else 0.0; s.update()
    def sizeHint(s): return QSize(300, 62 if s.desc else 50)
    def minimumSizeHint(s): return QSize(200, s.sizeHint().height())
    def hitButton(s, pos): return s.rect().contains(pos)
    def _is_last(s):
        w = s.parentWidget(); lay = w.layout() if w else None
        return bool(lay) and lay.indexOf(s) == lay.count() - 1
    def paintEvent(s, e):
        line = s.line and not s._is_last(); p = QPainter(s); p.setRenderHint(QPainter.RenderHint.Antialiasing); W, H = s.width(), s.height()
        sw, sh = 42, 24; sx, sy = W - sw - 2, (H - sh) / 2 - (1 if line else 0)
        off, on = QColor("#c5d0c8"), QColor(ACCENT_HEX); k = s._x
        c = QColor(int(off.red() + (on.red() - off.red()) * k), int(off.green() + (on.green() - off.green()) * k), int(off.blue() + (on.blue() - off.blue()) * k))
        if not s.isEnabled(): c.setAlpha(110)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(c); p.drawRoundedRect(QRectF(sx, sy, sw, sh), sh / 2, sh / 2)
        p.setBrush(QColor("#ffffff")); d = sh - 6; p.drawEllipse(QRectF(sx + 3 + (sw - d - 6) * k, sy + 3, d, d))
        if s.hasFocus(): p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(ACCENT_HEX), 1.5)); p.drawRoundedRect(QRectF(sx - 2, sy - 2, sw + 4, sh + 4), sh / 2 + 2, sh / 2 + 2)
        f = s.font(); fm = QFontMetrics(f); tw = max(40, sx - 16); p.setPen(QColor(INK_HEX) if s.isEnabled() else QColor("#9aa89e")); p.setFont(f)
        if s.desc:
            f2 = s.font(); f2.setPixelSize(max(10, f.pixelSize() - 1) if f.pixelSize() > 0 else 12); fm2 = QFontMetrics(f2)
            p.drawText(QRectF(0, 7, tw, fm.height() + 2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, fm.elidedText(s.text(), Qt.TextElideMode.ElideRight, int(tw)))
            p.setFont(f2); p.setPen(QColor(MUTED_HEX)); p.drawText(QRectF(0, 9 + fm.height(), tw, fm2.height() + 2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, fm2.elidedText(s.desc, Qt.TextElideMode.ElideRight, int(tw)))
        else: p.drawText(QRectF(0, 0, tw, H - (2 if line else 0)), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, fm.elidedText(s.text(), Qt.TextElideMode.ElideRight, int(tw)))
        if line: p.setPen(QColor(LINE_HEX)); p.drawLine(0, H - 1, W, H - 1)

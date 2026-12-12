"""Crisp line icons (24-unit grid, 2px round strokes, Feather-style) drawn with QPainter, so no emoji and no extra files.
qicon("mic", "#123d1e", 18) -> QIcon.  nav_icon(name) -> sidebar icon with a dark 'checked' state."""
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPainterPath, QPixmap, QColor, QPen, QIcon, QBrush

def _P(p, pts, close=False):
    path = QPainterPath(QPointF(*pts[0]))
    for q in pts[1:]: path.lineTo(QPointF(*q))
    if close: path.closeSubpath()
    p.drawPath(path)
def _L(p, x1, y1, x2, y2): p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
def _C(p, x, y, r): p.drawEllipse(QPointF(x, y), r, r)

def i_sliders(p):
    for y, kx in ((6, 8), (12, 16), (18, 10)): _L(p, 3, y, 21, y); p.setBrush(QColor("#ffffff") if False else Qt.BrushStyle.NoBrush); _C(p, kx, y, 2.4)
def i_keyboard(p):
    p.drawRoundedRect(QRectF(2, 6, 20, 12), 2.5, 2.5)
    for x in (6.5, 10.5, 14.5, 18): _L(p, x, 10, x + 0.01, 10)
    _L(p, 7, 14, 17, 14)
def i_mic(p):
    p.drawRoundedRect(QRectF(9, 2, 6, 11), 3, 3); p.drawArc(QRectF(5, 6, 14, 12), 180 * 16, 180 * 16); _L(p, 12, 18, 12, 22); _L(p, 8.5, 22, 15.5, 22)
def i_wave(p):
    for x, h in ((4, 5), (8, 11), (12, 17), (16, 9), (20, 5)): _L(p, x, 12 - h / 2, x, 12 + h / 2)
def i_globe(p):
    _C(p, 12, 12, 10); p.drawEllipse(QPointF(12, 12), 4.2, 10); _L(p, 2, 12, 22, 12)
def i_type(p):
    _P(p, [(4, 7), (4, 4), (20, 4), (20, 7)]); _L(p, 9, 20, 15, 20); _L(p, 12, 4, 12, 20)
def i_info(p): _C(p, 12, 12, 10); _L(p, 12, 16, 12, 12); _L(p, 12, 8, 12.01, 8)
def i_instagram(p): p.drawRoundedRect(QRectF(3, 3, 18, 18), 5, 5); _C(p, 12, 12, 4); _L(p, 17.4, 6.6, 17.41, 6.6)
def i_facebook(p):
    pa = QPainterPath(QPointF(18, 2)); pa.lineTo(15, 2); pa.cubicTo(12.2, 2, 10, 4.2, 10, 7); pa.lineTo(10, 10); pa.lineTo(7, 10); pa.lineTo(7, 14); pa.lineTo(10, 14); pa.lineTo(10, 22)
    pa.lineTo(14, 22); pa.lineTo(14, 14); pa.lineTo(17, 14); pa.lineTo(18, 10); pa.lineTo(14, 10); pa.lineTo(14, 7); pa.cubicTo(14, 6.4, 14.4, 6, 15, 6); pa.lineTo(18, 6); pa.closeSubpath(); p.drawPath(pa)
def i_cart(p):
    _C(p, 9, 20.5, 1.3); _C(p, 19, 20.5, 1.3); pa = QPainterPath(QPointF(1.5, 2)); pa.lineTo(5, 2); pa.lineTo(7.6, 15); pa.cubicTo(7.8, 16, 8.7, 16.7, 9.7, 16.7); pa.lineTo(18.6, 16.7)
    pa.cubicTo(19.6, 16.7, 20.5, 16, 20.7, 15); pa.lineTo(22, 7.5); pa.lineTo(6, 7.5); p.drawPath(pa)
def i_user(p): _C(p, 12, 8, 4); p.drawArc(QRectF(4, 14, 16, 14), 0, 180 * 16)
def i_shield(p):
    pa = QPainterPath(QPointF(12, 22)); pa.cubicTo(12, 22, 20, 18, 20, 12); pa.lineTo(20, 5); pa.lineTo(12, 2); pa.lineTo(4, 5); pa.lineTo(4, 12); pa.cubicTo(4, 18, 12, 22, 12, 22); p.drawPath(pa)
def i_download(p): _L(p, 12, 3, 12, 15); _P(p, [(7, 10.5), (12, 15.5), (17, 10.5)]); _L(p, 4, 20, 20, 20)
def i_clock(p): _C(p, 12, 12, 10); _P(p, [(12, 6), (12, 12), (16.5, 14.5)])
def i_gear(p):
    for a in range(8):
        p.save(); p.translate(12, 12); p.rotate(a * 45); _L(p, 0, -8.6, 0, -11); p.restore()
    _C(p, 12, 12, 7.2); _C(p, 12, 12, 2.8)
def i_chev_r(p): _P(p, [(9, 5), (16, 12), (9, 19)])
def i_chev_l(p): _P(p, [(15, 5), (8, 12), (15, 19)])
def i_chev_d(p): _P(p, [(5, 9), (12, 16), (19, 9)])
def i_chev_u(p): _P(p, [(5, 15), (12, 8), (19, 15)])
def i_check(p): _P(p, [(4, 12.5), (9.5, 18), (20, 6.5)])
def i_x(p): _L(p, 6, 6, 18, 18); _L(p, 18, 6, 6, 18)
def i_alert(p): _P(p, [(12, 3), (22, 20), (2, 20)], True); _L(p, 12, 10, 12, 14.5); _L(p, 12, 17.3, 12.01, 17.3)
def i_translate(p):
    _P(p, [(3, 6), (13, 6)]); _L(p, 8, 4, 8, 6); _P(p, [(5, 6), (6.5, 11), (11, 14.5)]); _P(p, [(11, 6), (9.5, 11), (4.5, 15)])
    _P(p, [(13, 21), (17, 11), (21, 21)]); _L(p, 14.6, 17, 19.4, 17)
def i_eye_off(p): _P(p, [(3, 3), (21, 21)]); p.drawArc(QRectF(3, 7, 18, 10), 0, 180 * 16); p.drawArc(QRectF(3, 7, 18, 10), 180 * 16, 180 * 16)
def i_power(p): _L(p, 12, 2, 12, 12); p.drawArc(QRectF(5, 5, 14, 15), 125 * 16, 290 * 16 * -1 if False else -290 * 16)
def i_swap(p): _L(p, 4, 8, 20, 8); _P(p, [(16, 4), (20, 8), (16, 12)]); _L(p, 20, 16, 4, 16); _P(p, [(8, 12), (4, 16), (8, 20)])
def i_history(p): i_clock(p)
def i_refresh(p): p.drawArc(QRectF(4, 4, 16, 16), 40 * 16, 280 * 16); _P(p, [(19, 3), (19, 8), (14, 8)])
def i_link(p): _P(p, [(14, 4), (20, 4), (20, 10)]); _L(p, 20, 4, 11, 13); _P(p, [(18, 14), (18, 20), (4, 20), (4, 6), (10, 6)])

ICONS = {k[2:]: v for k, v in dict(globals()).items() if k.startswith("i_")}

def draw_icon(p, name, x, y, size, color, width=2.0):
    """Draw icon `name` inside the square (x, y, size, size) on QPainter p."""
    p.save(); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.translate(x, y); k = size / 24.0; p.scale(k, k)
    pen = QPen(QColor(color), width); pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin); p.setPen(pen); p.setBrush(Qt.BrushStyle.NoBrush)
    ICONS[name](p); p.restore()

def pixmap(name, color="#123d1e", size=18, width=2.0):
    dpr = 2.0; pm = QPixmap(int(size * dpr), int(size * dpr)); pm.setDevicePixelRatio(dpr); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); draw_icon(p, name, 0, 0, size, color, width); p.end(); return pm

def qicon(name, color="#123d1e", size=18, width=2.0): return QIcon(pixmap(name, color, size, width))

def nav_icon(name, off="#d8e6cf", on="#123d1e", size=18):
    ic = QIcon(); ic.addPixmap(pixmap(name, off, size), QIcon.Mode.Normal, QIcon.State.Off); ic.addPixmap(pixmap(name, on, size), QIcon.Mode.Normal, QIcon.State.On); return ic

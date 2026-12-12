"""Line icons (Lucide, ISC licence) rendered from assets/icons/*.svg in any colour. No emoji anywhere in the UI."""
import os
from PyQt6.QtCore import Qt, QByteArray, QRectF
from PyQt6.QtGui import QPixmap, QPainter, QIcon, QGuiApplication
from PyQt6.QtSvg import QSvgRenderer

_cache, _files = {}, {}

def _dpr():
    s = QGuiApplication.primaryScreen(); return max(1.0, s.devicePixelRatio()) if s else 1.0

def _svg(name, color, stroke):
    from .theme import asset
    path = asset(os.path.join("icons", name + ".svg"))
    try:
        with open(path, encoding="utf-8") as f: t = f.read()
    except OSError: t = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"/>'
    return t.replace("currentColor", color).replace('stroke-width="2"', f'stroke-width="{stroke}"')

def pixmap(name, color="#16251b", size=20, stroke=2.0):
    """Crisp pixmap of an icon. size = logical pixels."""
    size = max(8, int(round(size))); d = _dpr(); key = (name, color, size, stroke, d)
    pm = _cache.get(key)
    if pm is None:
        px = int(size * d); pm = QPixmap(px, px); pm.fill(Qt.GlobalColor.transparent)
        r = QSvgRenderer(QByteArray(_svg(name, color, stroke).encode("utf-8"))); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r.render(p, QRectF(0, 0, px, px)); p.end(); pm.setDevicePixelRatio(d); _cache[key] = pm
    return pm

def icon(name, color="#16251b", size=20, active=None, stroke=2.0):
    """QIcon; if 'active' is given, that colour is used when the button is checked."""
    ic = QIcon(); ic.addPixmap(pixmap(name, color, size, stroke), QIcon.Mode.Normal, QIcon.State.Off)
    ic.addPixmap(pixmap(name, active or color, size, stroke), QIcon.Mode.Normal, QIcon.State.On)
    return ic

def png(name, color="#16251b", size=18, stroke=2.0):
    """Path of a PNG file (for Qt style sheets and rich text, which cannot use SVG without extra plugins)."""
    key = (name, color, size, stroke)
    if key in _files and os.path.isfile(_files[key]): return _files[key]
    from ..settings import DATA
    d = os.path.join(DATA, "cache"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{name}-{color.lstrip('#')}-{size}-{str(stroke).replace('.', '_')}.png")
    if not os.path.isfile(f):
        pm = QPixmap(size * 2, size * 2); pm.fill(Qt.GlobalColor.transparent)
        r = QSvgRenderer(QByteArray(_svg(name, color, stroke).encode("utf-8"))); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing); r.render(p, QRectF(0, 0, size * 2, size * 2)); p.end(); pm.save(f)
    _files[key] = f; return f

def url(path): return path.replace("\\", "/")

def tag(name, color, size=16, stroke=2.0):
    """<img> for QLabel rich text."""
    return f'<img src="{url(png(name, color, size, stroke))}" width="{size}" height="{size}" style="vertical-align:middle">'

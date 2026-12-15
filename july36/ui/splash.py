"""Start-up window, drawn in code: dark green board with drifting Bangla and English letters, a cream card with the name in the brand font
(Bungee, or Baloo Da 2 for Bangla), a segmented progress bar and the credits. When a new version exists the card offers
'Update now' and 'Minimize' (there is no close button); while it downloads the bar shows the progress and Minimize puts it in a corner card."""
import math, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPainterPath, QGuiApplication, QLinearGradient, QPen, QFontMetricsF
from PyQt6.QtWidgets import QWidget
from .theme import SANS, font, brand_fam, brand_name
from .. import i18n, VERSION, BRAND, COMPANY

SERIF = ["Georgia", "Cambria", "Noto Serif", "DejaVu Serif", "Nirmala UI", "serif"]
BG1, BG2, CARD, INK, RED, GOLD, SHADOW = QColor("#1c3a29"), QColor("#2e4f3b"), QColor("#f2e8c9"), QColor("#16422a"), QColor("#c0392b"), QColor("#d4912a"), QColor("#0e2418")
GLYPHS = "কখগঘঙচছজঝটঠডঢণতথদধনপফবভমযরলশষসহঅআইঈউএঐওঔ" + "ABCDEFGHIJKLMNOPQRSTUVWXYZabdegkmnrstuy"
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class Splash(QWidget):
    skipped = pyqtSignal(); closed = pyqtSignal(); update_go = pyqtSignal(); minimize = pyqtSignal()
    def __init__(s, first_run=False):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        s.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); s.setMouseTracking(True)
        s.target, s.disp, s.text, s.t0, s.leaving, s.t_leave = 0.0, 0.0, i18n.t("Starting…"), time.time(), False, 0.0
        s.offer, s.hit, s.hover, s.downloading = None, {}, None, False
        scr = QGuiApplication.primaryScreen().availableGeometry(); w = int(min(860, scr.width() * 0.72)); s.resize(w, int(w * 0.62)); s.move(scr.center() - s.rect().center()); s.setWindowTitle(BRAND)
        r = random.Random(36); s.bits = [(r.choice(GLYPHS), r.random(), r.random(), 0.16 + r.random() * 0.34, r.random() * 6.28, 0.05 + r.random() * 0.07, r.uniform(-14, 14)) for _ in range(26)]
        s.tm = QTimer(s); s.tm.timeout.connect(s._tick); s.tm.start(33); s.show()
    def progress(s, pct, text=None):
        s.target = max(0.0, min(100.0, float(pct)))
        if text: s.text = i18n.t(text)
    def offer_update(s, version, wait=0): s.offer, s.downloading = version, False
    def begin_download(s): s.offer, s.downloading = None, True
    def finish(s):
        if not s.leaving: s.leaving, s.t_leave = True, time.time()
    def _tick(s):
        s.disp += (s.target - s.disp) * 0.12
        if s.leaving and time.time() - s.t_leave > 0.32: s.tm.stop(); s.hide(); s.closed.emit(); s.deleteLater(); return
        s.update()
    def keyPressEvent(s, e):
        if e.key() == Qt.Key.Key_Escape and not (s.offer or s.downloading): s.skipped.emit()
        elif e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and s.offer: s.update_go.emit()
    def mouseMoveEvent(s, e):
        h = next((k for k, r in s.hit.items() if r.contains(e.position())), None) if (s.offer or s.downloading) else None
        if h != s.hover: s.hover = h; s.setCursor(Qt.CursorShape.PointingHandCursor if h else Qt.CursorShape.ArrowCursor)
    def mousePressEvent(s, e):
        s.setFocus()
        for k, r in s.hit.items():
            if r.contains(e.position()):
                if k == "go": s.update_go.emit()
                else: s.minimize.emit()
                return
    def _wordmark(s, p, rect, px):
        """'Bayannor Kontho' in Bungee, or the Bangla name in Baloo Da 2, centred in rect (the number in red)."""
        a, b = "বায়ান্নর", "কন্ঠ"; bn = True                                                          # the start-up card always shows the full Bangla name
        while True:                                                                                    # shrink until the whole name fits inside the card
            f = font(brand_fam(bn), px); fm = QFontMetricsF(f)
            if px <= 20 * 0.5 or fm.horizontalAdvance(a + "  " + b) <= rect.width() - 56 * (rect.width() / 580.0): break
            px *= 0.94
        p.setFont(f)
        wa, wb, sp = fm.horizontalAdvance(a), fm.horizontalAdvance(b), fm.horizontalAdvance(" ") * 0.8; x = rect.center().x() - (wa + sp + wb) / 2; base = rect.center().y() + (fm.ascent() - fm.descent()) / 2
        p.setPen(INK); p.drawText(QPointF(x, base), a); p.setPen(RED); p.drawText(QPointF(x + wa + sp, base), b)
    def _button(s, p, key, r, text, k, primary):
        s.hit[key] = r; hov = s.hover == key
        if primary: p.setBrush(QColor("#0d2e1b") if hov else INK); p.setPen(Qt.PenStyle.NoPen)
        else: p.setBrush(QColor(22, 66, 42, 30) if hov else Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(22, 66, 42, 150), 1.4 * k))
        p.drawRoundedRect(r, 5 * k, 5 * k); p.setPen(QColor("#f2e8c9") if primary else INK); p.setFont(font(SANS, 12.5 * k, True)); p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
    def paintEvent(s, e):
        W, H = s.width(), s.height(); k = W / 720.0; t = time.time() - s.t0; p = QPainter(s)
        for h in (QPainter.RenderHint.Antialiasing, QPainter.RenderHint.TextAntialiasing, QPainter.RenderHint.SmoothPixmapTransform): p.setRenderHint(h)
        a = ease(t / 0.4)
        if s.leaving: a *= 1.0 - ease((time.time() - s.t_leave) / 0.3)
        p.setOpacity(a); board = QPainterPath(); board.addRoundedRect(QRectF(0.5, 0.5, W - 1, H - 1), 20 * k, 20 * k); p.setClipPath(board)
        g = QLinearGradient(0, 0, W * 0.4, H); g.setColorAt(0, BG1); g.setColorAt(1, BG2); p.fillRect(s.rect(), g)
        for ch, fx, fy, fs, ph, al, rot in s.bits:                                                    # drifting letters
            c = QColor(236, 244, 226); c.setAlphaF(al * (0.8 + 0.2 * math.sin(t * 0.9 + ph))); p.setPen(c); p.setFont(font(SERIF, 70 * k * (0.6 + fs * 2.6), True))
            p.save(); p.translate(fx * W + math.sin(t * 0.35 + ph) * 12 * k, fy * H + math.cos(t * 0.28 + ph) * 10 * k - ((t * 6 * fs) % 12) * k); p.rotate(rot + math.sin(t * 0.3 + ph) * 3)
            p.drawText(QRectF(-120 * k, -120 * k, 240 * k, 240 * k), Qt.AlignmentFlag.AlignCenter, ch); p.restore()
        cw, ch_ = 580 * k, 226 * k; cx, cy = (W - cw) / 2, 74 * k; card = QRectF(cx, cy, cw, ch_); off = 9 * k
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(SHADOW); p.drawRoundedRect(card.translated(off, off), 6 * k, 6 * k)                                 # hard offset shadow
        p.setBrush(CARD); p.setPen(QPen(QColor("#14301f"), 2.2 * k)); p.drawRoundedRect(card, 6 * k, 6 * k)
        p.setPen(RED); p.setFont(font(SERIF, 26 * k, True)); p.drawText(QRectF(cx + 14 * k, cy + 6 * k, 48 * k, 38 * k), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "ক")
        p.setPen(GOLD); p.drawText(QRectF(cx + cw - 62 * k, cy + 6 * k, 48 * k, 38 * k), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "অ")
        p.setPen(RED); p.setFont(font(SERIF, 10.5 * k, False, False, 2.6 * k)); p.drawText(QRectF(cx, cy + 16 * k, cw, 18 * k), Qt.AlignmentFlag.AlignCenter, i18n.t("VOICE TYPING · EST. 2026"))
        s._wordmark(p, QRectF(cx, cy + 36 * k, cw, 80 * k), 54 * k)
        p.setPen(QPen(RED, 2.4 * k, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); sw = QPainterPath(); sw.moveTo(cx + cw * 0.3, cy + 117 * k); sw.quadTo(cx + cw * 0.5, cy + 124 * k, cx + cw * 0.7, cy + 117 * k); p.drawPath(sw)
        p.setPen(INK); p.setFont(font(SERIF, 14.5 * k, False, True)); p.drawText(QRectF(cx, cy + 126 * k, cw, 26 * k), Qt.AlignmentFlag.AlignCenter, i18n.t("Speak in any tongue. Watch it type."))
        bx, by, bw, bh, n, gap = cx + 38 * k, cy + 168 * k, cw - 76 * k, 14 * k, 10, 4 * k
        s.hit = {}
        if s.offer:                                                                                     # ---- update offer: Update now / Minimize
            p.setPen(INK); p.setFont(font(SANS, 12.5 * k, True)); p.drawText(QRectF(bx, cy + 154 * k, bw, 20 * k), Qt.AlignmentFlag.AlignCenter, f"{i18n.t('A new version is available')}: {i18n.digits(s.offer)}")
            bwid, bhh = 150 * k, 28 * k; y = cy + 178 * k; s._button(p, "go", QRectF(W / 2 - bwid - 8 * k, y, bwid, bhh), i18n.t("Update now"), k, True); s._button(p, "min", QRectF(W / 2 + 8 * k, y, bwid, bhh), i18n.t("Minimize"), k, False)
        else:                                                                                           # ---- segmented progress bar
            sgw = (bw - gap * (n - 1)) / n; f = s.disp / 100.0 * n
            if s.downloading: by -= 18 * k
            for i in range(n):
                r = QRectF(bx + i * (sgw + gap), by, sgw, bh); part = max(0.0, min(1.0, f - i)); p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(22, 66, 42, 90), 1.2 * k)); p.drawRoundedRect(r, 3 * k, 3 * k)
                if part > 0: p.setPen(Qt.PenStyle.NoPen); p.setBrush(INK); p.drawRoundedRect(QRectF(r.x(), r.y(), max(4 * k, r.width() * part), r.height()), 3 * k, 3 * k)
            p.setPen(QColor(22, 66, 42, 190)); p.setFont(font(SANS, 10.5 * k)); p.drawText(QRectF(bx, by + bh + 4 * k, bw * 0.75, 16 * k), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, s.text)
            p.drawText(QRectF(bx + bw * 0.75, by + bh + 4 * k, bw * 0.25, 16 * k), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, i18n.digits(f"{int(s.disp)}%"))
            if s.downloading: s._button(p, "min", QRectF(W / 2 - 60 * k, by + bh + 24 * k, 120 * k, 22 * k), i18n.t("Minimize"), k, False)
        fy = cy + ch_ + off + 40 * k; c = QColor(242, 232, 201, 215); p.setPen(c); p.setFont(font(SANS, 11.5 * k, False, False, 0.8 * k))
        bits = [f"{i18n.t('Powered by')} {COMPANY.replace(' ', '')}°", f"{i18n.t('Developed by')} {i18n.t('Arman')}", f"{i18n.t('Version')} {i18n.digits(VERSION)}"]
        p.drawText(QRectF(0, fy, W, 22 * k), Qt.AlignmentFlag.AlignCenter, "      ·      ".join(bits))
        p.setPen(QColor(242, 232, 201, 90)); p.setFont(font(SERIF, 12 * k, False, True)); p.drawText(QRectF(0, fy + 24 * k, W, 20 * k), Qt.AlignmentFlag.AlignCenter, "ক · খ · গ   A · B · C")

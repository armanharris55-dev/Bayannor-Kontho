"""The PRIVATE admin window. Only the admin installer opens it (it starts with the app and is in the tray menu); the public app has no code path to it."""
import threading
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QLineEdit, QScrollArea
from .settings_win import CSS, card, row, btn, st, page
from .theme import app_icon, ACCENT_D_HEX, RED_HEX
from .widgets import Switch
from .. import i18n, features, cloud, admin
from ..i18n import t as tr


class AdminWindow(QWidget):
    admin_data = pyqtSignal(object)
    def __init__(s, cfg, app):
        super().__init__(); s.setObjectName("root"); s.cfg, s.app = cfg, app; s.setWindowTitle("Bayannor Kontho Admin"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(860, 760); s.setMinimumSize(640, 520)
        s.lay = QVBoxLayout(s); s.lay.setContentsMargins(0, 0, 0, 0); s.admin_data.connect(s._ad_show); s.holder = None; s._reload()
    def _reload(s):
        """(Re)draw: the password screen while locked, the dashboard once unlocked."""
        if s.holder is not None: s.lay.removeWidget(s.holder); s.holder.deleteLater()
        s.holder = s._build(); s.lay.addWidget(s.holder)
        if admin.unlocked() or True: s.app.refresh_gates()                                   # Settings and the toolbar follow the lock state
    def _wrap(s, title, sub, cards):
        return page(title, sub, *cards)
    def closeEvent(s, e): s.app.save(); e.accept()
    def _build(s):
        c, v = card("Admin access", icon="shield-check")
        if not admin.unlocked():
            t = QLabel("This is the private admin build. Enter the password to open every feature on this PC and to see the numbers."); t.setWordWrap(True); t.setObjectName("sub"); v.addWidget(t)
            s.ad_pw = QLineEdit(); s.ad_pw.setEchoMode(QLineEdit.EchoMode.Password); s.ad_pw.setPlaceholderText("Admin password"); s.ad_msg = QLabel(""); s.ad_msg.setWordWrap(True); s.ad_msg.setTextFormat(Qt.TextFormat.RichText)
            go = btn("Unlock", "shield-check", "primary", "#ffffff"); go.setMinimumHeight(38); go.clicked.connect(s._ad_unlock); s.ad_pw.returnPressed.connect(s._ad_unlock)
            w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(8); h.addWidget(s.ad_pw, 1); h.addWidget(go); v.addWidget(w); v.addWidget(s.ad_msg)
            return s._wrap("Admin", "Only you can open this.", [c])
        t = QLabel(st("ok", "Admin access is ON. Every feature is open on this PC. Press Lock to see the app the way your users see it.")); t.setWordWrap(True); t.setTextFormat(Qt.TextFormat.RichText); v.addWidget(t)
        lk = btn("Lock again", "eye-off"); lk.clicked.connect(s._ad_lock); v.addWidget(lk, 0, Qt.AlignmentFlag.AlignLeft)
        # numbers
        c2, v2 = card("Numbers", "Downloads come from GitHub. The other numbers come from your server (admin_server/worker.js) and count only people who left sharing on.", "download")
        s.ad_nums = {}; g = QGridLayout(); g.setHorizontalSpacing(24); g.setVerticalSpacing(10)
        for i, (k, lab) in enumerate((("dl", "Downloads (GitHub, updates included)"), ("installs", "Installed (ever)"), ("running", "Running now"), ("day", "Active in the last 24 hours"), ("gone", "Uninstalled"), ("active", "Installed now (not uninstalled)"))):
            l = QLabel(tr(lab)); l.setObjectName("sub"); n = QLabel("-"); n.setStyleSheet(f"font-size:20px;font-weight:800;color:{ACCENT_D_HEX}"); s.ad_nums[k] = n
            g.addWidget(l, (i // 2) * 2, i % 2); g.addWidget(n, (i // 2) * 2 + 1, i % 2)
        gw = QWidget(); gw.setLayout(g); v2.addWidget(gw)
        s.ad_vers = QLabel(""); s.ad_vers.setWordWrap(True); s.ad_vers.setObjectName("sub"); v2.addWidget(s.ad_vers)
        rb = btn("Refresh numbers", "refresh-cw"); rb.clicked.connect(s._ad_refresh); s.ad_status = QLabel(""); s.ad_status.setWordWrap(True); s.ad_status.setTextFormat(Qt.TextFormat.RichText)
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.addWidget(rb); h.addWidget(s.ad_status, 1); v2.addWidget(w)
        # server
        c3, v3 = card("Your server", "Deploy admin_server/worker.js on Cloudflare (free), then paste its address and the admin token here. The token is kept encrypted on this PC.", "globe")
        s.ad_url = QLineEdit(s.cfg.get("admin_server", "") or cloud.server_url(None)); s.ad_url.setPlaceholderText("https://bayannor-kontho-stats.YOURNAME.workers.dev"); s.ad_url.editingFinished.connect(lambda: s._set("admin_server", s.ad_url.text().strip()))
        s.ad_tok = QLineEdit(admin.load_token()); s.ad_tok.setEchoMode(QLineEdit.EchoMode.Password); s.ad_tok.setPlaceholderText("Admin token"); s.ad_tok.editingFinished.connect(lambda: admin.save_token(s.ad_tok.text()))
        v3.addWidget(row("Server address", s.ad_url)); v3.addWidget(row("Admin token", s.ad_tok))
        # features
        c4, v4 = card("Features for everybody", "Switch ON = every user can use it. OFF = users see Coming soon. You always see everything while Admin access is ON.", "sliders-horizontal")
        s.ad_sw = {}
        for fid, en, bn, _ in features.FEATURES:
            sw = Switch(bn if i18n.is_bn() else en, "Everybody can use it" if features.public(fid) else "Users see Coming soon"); sw.setChecked(features.public(fid)); s.ad_sw[fid] = sw; v4.addWidget(sw)
        pb = btn("Publish to everybody", "send", "primary", "#ffffff"); pb.setMinimumHeight(38); pb.clicked.connect(s._ad_publish); s.ad_pub = QLabel(""); s.ad_pub.setWordWrap(True); s.ad_pub.setTextFormat(Qt.TextFormat.RichText)
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(12); h.addWidget(pb); h.addWidget(s.ad_pub, 1); v4.addWidget(w)
        QTimer.singleShot(300, s._ad_refresh)
        return s._wrap("Admin", "Numbers and switches. Only you see this.", [c, c2, c4, c3])
    def _ad_rebuild(s): QTimer.singleShot(0, s._reload)
    def _ad_unlock(s):
        if admin.unlock(s.ad_pw.text()): s._ad_rebuild(); return
        w = admin.wait_seconds(); s.ad_msg.setText(st("bad", f"Too many wrong tries. Wait {w} seconds." if w else "Wrong password.")); s.ad_pw.selectAll()
    def _ad_lock(s): admin.lock(); s._ad_rebuild()
    def _ad_refresh(s):
        s.ad_status.setText(st("info", "Loading…")); url, tok = s.ad_url.text().strip(), s.ad_tok.text().strip()
        def run():
            r = {"errors": []}
            try: r["dl"] = admin.github_downloads()
            except Exception as e: r["errors"].append("GitHub: " + admin.why(e))
            if url and tok:
                try: r["srv"] = admin.server_stats(url, tok)
                except Exception as e: r["errors"].append("Server: " + admin.why(e))
            else: r["errors"].append("Server not set up yet: only the GitHub downloads are shown.")
            s.admin_data.emit(r)
        threading.Thread(target=run, daemon=True).start()
    def _ad_show(s, r):
        n = s.ad_nums
        if "dl" in r: n["dl"].setText(f"{r['dl'][0]:,}")
        sv = r.get("srv")
        if sv:
            for k, key in (("installs", "installs"), ("running", "running"), ("day", "last24h"), ("gone", "uninstalled"), ("active", "active")): n[k].setText(f"{sv.get(key, 0):,}")
            s.ad_vers.setText(tr("Versions in use") + ": " + ", ".join(f"{k}: {v}" for k, v in sorted(sv.get("versions", {}).items(), reverse=True)))
        elif "dl" in r: s.ad_vers.setText(tr("Downloads per release") + ": " + ", ".join(f"{t}: {c}" for t, c in r["dl"][1][:8]))
        s.ad_status.setText(st("bad", " ".join(r["errors"])) if r["errors"] else st("ok", "Updated."))
    def _ad_publish(s):
        flags = {fid: sw.isChecked() for fid, sw in s.ad_sw.items()}; features.save_remote(flags); url, tok = s.ad_url.text().strip(), s.ad_tok.text().strip()
        if not (url and tok): s.ad_pub.setText(st("warn", "Saved on this PC only. Set the server address and token to publish to everybody.")); return
        s.ad_pub.setText(st("info", "Publishing…"))
        def run():
            try: admin.publish_flags(url, tok, flags); m = st("ok", "Published. Users get it within the hour.")
            except Exception as e: m = st("bad", admin.why(e))
            QTimer.singleShot(0, lambda: s.ad_pub.setText(m))
        threading.Thread(target=run, daemon=True).start()

    def _set(s, k, v): s.cfg[k] = v; s.app.save()

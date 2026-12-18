"""The PRIVATE admin window. Only the admin installer opens it (it starts with the app and is in the tray menu); the public app has no code path to it."""
import threading, time
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QLineEdit, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QComboBox
from .settings_win import CSS, card, row, btn, st, page
from .theme import app_icon, ACCENT_D_HEX, RED_HEX
from .widgets import Switch
from .. import i18n, features, cloud, admin
from ..i18n import t as tr


ACT_NAMES = {"translate": "Translate selected text", "pad": "Translator pad", "voice": "Voice typing", "voice_translate": "Voice + translate", "history": "History", "settings": "Settings",
             "language": "Language switch", "keys": "Key list", "update_check": "Check for updates", "typing": "Typing"}
FILTERS = ("All users", "Active now", "Not updated yet", "Updated to the latest", "Uninstalled")

def ago(sec):
    sec = max(0, int(sec))
    if sec < 90: return "just now"
    if sec < 3600: return f"{sec // 60} min ago"
    if sec < 86400: return f"{sec // 3600} h ago"
    return f"{sec // 86400} days ago"
def mins(m):
    m = int(round(m)); return f"{m // 60}h {m % 60:02d}m" if m >= 60 else f"{m} min"
def when(ts): return time.strftime("%d %b %Y, %H:%M", time.localtime(ts)) if ts else "-"
def vkey(v):
    from ..updater import parse_version
    try: return tuple(parse_version(v) or ())
    except Exception: return ()


class AdminWindow(QWidget):
    admin_data = pyqtSignal(object)
    admin_user = pyqtSignal(object)
    def __init__(s, cfg, app):
        super().__init__(); s.setObjectName("root"); s.cfg, s.app = cfg, app; s.setWindowTitle("Bayannor Kontho Admin"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(860, 760); s.setMinimumSize(640, 520)
        s.lay = QVBoxLayout(s); s.lay.setContentsMargins(0, 0, 0, 0); s.admin_data.connect(s._ad_show); s.admin_user.connect(s._ad_user_show); s.holder = None; s._users, s._latest, s._countries, s._now = [], "", {}, 0
        s.auto = QTimer(s); s.auto.timeout.connect(lambda: s.isVisible() and admin.unlocked() and s._ad_refresh()); s.auto.start(30000)          # the list refreshes itself every 30 seconds
        s._reload()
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
        # users
        c5, v5 = card("Users", "Who has the newest version, who has not, where they are, when they were last here, and who has the app open right now.", "users")
        s.ad_sum = QLabel(""); s.ad_sum.setWordWrap(True); s.ad_sum.setTextFormat(Qt.TextFormat.RichText); v5.addWidget(s.ad_sum)
        s.ad_flt = QComboBox(); [s.ad_flt.addItem(tr(f)) for f in FILTERS]; s.ad_flt.activated.connect(lambda _=0: s._ad_fill()); v5.addWidget(row("Show", s.ad_flt))
        s.ad_tbl = QTableWidget(0, 10); s.ad_tbl.setHorizontalHeaderLabels([tr(x) for x in ("Status", "User", "Version", "Country", "City", "Opens", "Exits", "Time used", "Last seen", "First seen")])
        s.ad_tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); s.ad_tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows); s.ad_tbl.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        s.ad_tbl.verticalHeader().hide(); s.ad_tbl.setAlternatingRowColors(True); s.ad_tbl.setMinimumHeight(320); s.ad_tbl.setShowGrid(False); s.ad_tbl.horizontalHeader().setStretchLastSection(True)
        s.ad_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents); s.ad_tbl.itemSelectionChanged.connect(s._ad_pick); v5.addWidget(s.ad_tbl)
        s.ad_detail = QLabel(tr("Click a user to see everything about them.")); s.ad_detail.setWordWrap(True); s.ad_detail.setTextFormat(Qt.TextFormat.RichText); s.ad_detail.setObjectName("sub"); v5.addWidget(s.ad_detail)
        s.ad_ctry = QLabel(""); s.ad_ctry.setWordWrap(True); s.ad_ctry.setObjectName("sub"); v5.addWidget(s.ad_ctry)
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
        return s._wrap("Admin", "Numbers, users and switches. Only you see this.", [c, c2, c5, c4, c3])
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
        if sv: s._ad_data(sv, r)
        elif "dl" in r: s.ad_vers.setText(tr("Downloads per release") + ": " + ", ".join(f"{t}: {c}" for t, c in r["dl"][1][:8]))
        s.ad_status.setText(st("bad", " ".join(r["errors"])) if r["errors"] else st("ok", "Updated."))
    def _ad_data(s, sv, r):
        s._users, s._countries, s._now = sv.get("users", []), sv.get("countries", {}), sv.get("at", int(time.time()))
        best = max([vkey(u["v"]) for u in s._users if not u.get("un")] + ([vkey(r["dl"][1][0][0].lstrip("vV"))] if r.get("dl") and r["dl"][1] else []) + [vkey("0")], default=())      # newest = the newest of what users run and the newest GitHub release
        s._latest = ".".join(str(x) for x in best) if best else ""
        s._ad_fill()
    def _is_new(s, u): return vkey(u["v"]) >= vkey(s._latest)
    def _ad_fill(s):
        us = [u for u in s._users]; f = s.ad_flt.currentIndex(); live = lambda u: u.get("on") and not u.get("un")
        tot = len([u for u in us if not u.get("un")]); new = len([u for u in us if not u.get("un") and s._is_new(u)]); now_ = len([u for u in us if live(u)])
        s.ad_sum.setText(f"<b>{tr('Newest version')}: {s._latest or '-'}</b> &nbsp; {st('ok', str(new) + ' ' + tr('updated'))} &nbsp; {st('warn', str(tot - new) + ' ' + tr('not updated yet'))} &nbsp; {st('info', str(now_) + ' ' + tr('active now'))}")
        us = [u for u in us if (f == 0) or (f == 1 and live(u)) or (f == 2 and not u.get("un") and not s._is_new(u)) or (f == 3 and not u.get("un") and s._is_new(u)) or (f == 4 and u.get("un"))]
        tb = s.ad_tbl; tb.blockSignals(True); tb.setRowCount(len(us))
        for i, u in enumerate(us):
            status, col = (("Uninstalled"), "#9a3412") if u.get("un") else ((("Active now"), "#15803d") if live(u) else (("Offline"), "#6b7c70"))
            new_ = s._is_new(u); cname = (s._countries.get(u.get("c") or "??", {}) or {}).get("name") or (u.get("c") or "-")
            vals = [("● " if live(u) else "") + tr(status), u["id"][:8].upper(), u["v"] + (" ✔" if new_ else " ⚠"), cname, u.get("ci") or "-", str(u.get("s", 0)), str(u.get("x", 0)), mins(u.get("m", 0)), ago(s._now - u["l"]) if u.get("l") else "-", when(u.get("f"))]
            for j, v in enumerate(vals):
                it = QTableWidgetItem(v); it.setData(Qt.ItemDataRole.UserRole, u["id"])
                if j == 0: it.setForeground(QColor(col))
                if j == 2: it.setForeground(QColor("#15803d" if new_ else "#b45309"))
                tb.setItem(i, j, it)
        tb.blockSignals(False)
        s.ad_ctry.setText(tr("Countries") + ": " + (" · ".join(f"{c['name']} {c['n']}" for c in sorted(s._countries.values(), key=lambda c: -c["n"])[:12]) or "-"))
    def _ad_pick(s):
        it = s.ad_tbl.selectedItems()
        if not it: return
        uid, url, tok = it[0].data(Qt.ItemDataRole.UserRole), s.ad_url.text().strip(), s.ad_tok.text().strip()
        if not (url and tok): return
        s.ad_detail.setText(tr("Loading…"))
        def run():
            try: d = admin.server_user(url, tok, uid)
            except Exception as e: d = {"error": admin.why(e)}
            s.admin_user.emit(d)
        threading.Thread(target=run, daemon=True).start()
    def _ad_user_show(s, d):
        if d.get("error"): s.ad_detail.setText(st("bad", d["error"])); return
        m, now_ = d["meta"], d.get("at", int(time.time())); live = m.get("o") == 1 and not m.get("un") and now_ - m["l"] < 420
        state = "Uninstalled" if m.get("un") else ("Active now" if live else "Offline")
        acts = " · ".join(f"{tr(ACT_NAMES.get(k, k))} <b>{n}</b>" for k, n in sorted(d.get("acts", {}).items(), key=lambda kv: -kv[1])) or tr("nothing yet")
        ev = "<br>".join(f"{when(t_)} — {tr('opened') if e == 'start' else tr('closed')}" for t_, e in reversed(d.get("events", [])[-10:])) or "-"
        cname = (s._countries.get(m.get("c") or "??", {}) or {}).get("name") or (m.get("c") or "-")
        s.ad_detail.setText(f"<b>{d['id'][:8].upper()}</b> — {tr(state)}, {tr('last seen')} {ago(now_ - m['l'])}<br>{tr('Version')} {m['v']} · {cname}{', ' + m['ci'] if m.get('ci') else ''} · {tr('first seen')} {when(m['f'])}<br>"
                            f"{tr('Opened')} {m.get('s', 0)} × · {tr('closed')} {m.get('x', 0)} × · {tr('used for')} {mins(m.get('m', 0))}<br><b>{tr('What they used')}:</b> {acts}<br><b>{tr('Recent opens and closes')}:</b><br>{ev}")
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

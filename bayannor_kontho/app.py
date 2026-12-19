"""Wires everything together: hook -> recorder -> Whisper -> (translate) -> text at the cursor.
Start-up is instant: the voice model downloads/loads in the BACKGROUND while typing and translation already work."""
import os, sys, threading, time, traceback
from PyQt6.QtCore import QObject, pyqtSignal, QTimer, QPoint, QUrl
from PyQt6.QtGui import QDesktopServices, QGuiApplication, QCursor
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QMessageBox
from . import settings, history, updater, i18n, sounds, mem, commands, features, cloud, admin
from .settings import log
from .audio import Recorder, refresh as refresh_audio, pick as pick_mic
from .stt import Engine, clean, model_key, SIZE_TXT
from .translate import Translator, TranslateError, download_offline_pack, langs
from .keyboard import Hook, inject
from .hf import why
from .ui.theme import app_icon
from .ui.splash import Splash
from .ui.toolbar import Toolbar
from .ui.caption import CaptionCard
from .ui.settings_win import SettingsWindow, PermissionDialog
from .ui.history_win import HistoryWindow
from .ui.chart_win import LayoutChart, BanglishGuide, BijoyGuide
from .ui.translate_ui import TranslateCard, StudyPad, TranslateChip
from . import translate as translate_mod
from .ui.update_dlg import UpdateDialog, UpdateToast, UpdateMini

class Bridge(QObject):
    ptt_start = pyqtSignal(); ptt_stop = pyqtSignal(bool); hotkey = pyqtSignal(str); captured = pyqtSignal(str)
    level = pyqtSignal(float); msg = pyqtSignal(str, str, int); state = pyqtSignal(str)
    progress = pyqtSignal(int, str); ready = pyqtSignal(); dl = pyqtSignal(str, int, str); models_changed = pyqtSignal()
    upd_found = pyqtSignal(object); upd_toast = pyqtSignal(object); upd_offer = pyqtSignal(str); upd_msg = pyqtSignal(str); upd_install = pyqtSignal(str); tr_card = pyqtSignal(object); upd_dl = pyqtSignal(); rclick = pyqtSignal(int, int); sel_end = pyqtSignal(int, int, bool); cap = pyqtSignal(str, str, str, str)

class HookCB:
    def __init__(s, b): s.b = b
    def ptt_start(s): s.b.ptt_start.emit()
    def ptt_stop(s, cancel): s.b.ptt_stop.emit(bool(cancel))
    def hotkey(s, n): s.b.hotkey.emit(n)
    def warn_blocked(s, title="", code=0, elevated=False):
        """Why English letters appear instead of Bangla. An administrator window never even reaches our keyboard hook, so when we got the key the window is NOT the problem: say what Windows really answered."""
        where = (" (" + title[:40] + ")") if title else ""
        if elevated: m = i18n.t("Can't type Bangla into this window") + where + ": " + i18n.t("it runs as administrator. Use a normal window, or start Bayannor Kontho as administrator.")
        else: m = i18n.t("Windows refused the typing here") + where + (f" [{code}]" if code else "") + ". " + i18n.t("Click inside the text first, then type again. If it keeps happening, restart Bayannor Kontho.")
        s.b.msg.emit(m, "err", 8000)
    def captured(s, c): s.b.captured.emit(c)
    def right_click(s, x, y): s.b.rclick.emit(x, y)
    def select_end(s, x, y, ib=False): s.b.sel_end.emit(x, y, ib)

class BayannorKontho:
    def __init__(s, qapp):
        s.qapp, s.cfg, s.b = qapp, settings.load(), Bridge()
        if s.cfg.get("ui_lang") not in ("en", "bn"):                      # first start: follow Windows (Bangla Windows -> Bangla app)
            from PyQt6.QtCore import QLocale; s.cfg["ui_lang"] = "bn" if QLocale.system().language() == QLocale.Language.Bengali else "en"
        i18n.set_lang(s.cfg["ui_lang"])
        from . import VERSION as _V
        if s.cfg.get("installed_version") != _V: s.cfg["installed_version"], s.cfg["installed_on"] = _V, time.time()          # when this version was first started
        s.engine, s.translator = Engine(s.cfg), Translator(s.cfg)
        s.rec = Recorder(lambda v: s.b.level.emit(v)); s.state = "idle"; s.t0 = 0.0; s.cap_key = None; s.ready = False
        s.splash = s.settings_win = s.perm = s.hist_win = s.upd_win = None
        s.busy, s.dl_pct, s.dl_txt, s.merr = set(), {}, {}, {}; s._gen = 0; s._tl = threading.local()          # model download/load state
        s.hook = Hook(HookCB(s.b), s.cfg); s.tb = Toolbar(s.cfg); s.icon, s.pix = app_icon()
        s._lay = {}; s._lay_t = QTimer(); s._lay_t.timeout.connect(s._layout_tick); s._lay_t.start(400)                     # Unicode in another language: its Windows layout
        s.cap = CaptionCard(s.cfg); s._last_partial, s._pbusy, s._partial_off = "", False, False; s._pt = QTimer(); s._pt.timeout.connect(s._partial_tick)          # live caption card (bottom right)
        b = s.b
        b.ptt_start.connect(s.on_ptt_start); b.ptt_stop.connect(s.on_ptt_stop); b.hotkey.connect(s.on_hotkey); b.captured.connect(s.on_captured)
        b.cap.connect(s.on_cap); b.level.connect(s.tb.push_level); b.msg.connect(lambda t, k, ms: s.tb.say(t, k, ms)); b.state.connect(s.on_state)
        b.progress.connect(s.on_progress); b.ready.connect(s.on_ready); b.dl.connect(s.on_dl); b.models_changed.connect(s.refresh_note); b.models_changed.connect(lambda: s.ready and s._next_dl())
        b.upd_found.connect(s.show_update); b.tr_card.connect(s.show_tr_card); b.upd_dl.connect(lambda: s.splash and s.splash.begin_download()); b.rclick.connect(s.show_tr_chip); b.sel_end.connect(s.on_select_end); b.upd_toast.connect(s.show_toast); b.upd_offer.connect(s.offer_on_splash); b.upd_install.connect(s.boot_install); b.upd_msg.connect(lambda m: QMessageBox.information(None, "Bayannor Kontho - Updates", m))
        s.tb.lang_changed.connect(s.set_lang); s.tb.mode_changed.connect(s.set_mode); s.tb.translate_changed.connect(s.save); s.tb.settings_req.connect(s.open_settings); s.tb.tr_open.connect(lambda: threading.Thread(target=s.translator.off.preload, daemon=True).start()); s.tb.guide_req.connect(s.open_guide); s.tb.chart_req.connect(s.open_chart); s.tb.update_req.connect(lambda: s.check_updates(True)); s.tb.study_req.connect(lambda: s.open_study())
        s.tb.history_req.connect(s.open_history); s.tb.moved.connect(s.save); s.tb.quit_req.connect(s.quit); s.tb.cancel_req.connect(s.cancel_recording)
        s.tray()

    # ---------- start / stop ----------
    def start(s):
        s.hook.start(); first = s.cfg.get("first_run", True)
        if s.gemini_on(): from . import gemini; gemini.warm(s.cfg["gemini_key"])           # open the Gemini connection now: the first sentence is already fast
        s.upd_toast_win, s._pending_toast, s._toast_seen = None, None, {}
        s._choice, s._choice_evt = None, threading.Event()
        if s.cfg.get("splash", True):
            s.splash = Splash(first_run=first); s.splash.skipped.connect(s.on_ready)                                        # Esc skips the start-up screen
            s.splash.update_go.connect(lambda: s._pick("go")); s.splash.minimize.connect(s._minimize_splash)
        s._upd, s._upd_evt = None, threading.Event()
        if s.cfg.get("auto_update", True): threading.Thread(target=s._boot_check, daemon=True).start()      # ask GitHub right away, while the start-up screen is showing
        else: s._upd_evt.set()
        threading.Thread(target=s._warmup, args=(3.8 if first else 1.3,), daemon=True).start()
    def _boot_check(s):
        try: s._upd = updater.check(); s.cfg["last_update_check"] = time.time()
        except Exception as e: log("start-up update check: " + str(e)[:160])
        finally: s._upd_evt.set()
    def _minimize_splash(s):
        """'Minimize' on the start-up screen. While an update downloads: a small progress card in the corner. Before that: start normally, the pop-up reminds later."""
        if not s.splash: return
        if s.splash.downloading: s.mini = UpdateMini()
        else: s._pick("later")
        s.splash.hide()
    def _pick(s, what):
        s._choice = what; s._choice_evt.set()
    def offer_on_splash(s, version):
        if s.splash: s.splash.offer_update(version)
    def _boot_update(s):
        """Runs in the start-up thread. A new version found at start is OFFERED on the start-up screen (Update now / Not now).
        Update now: it downloads while the screen shows progress, then installs and restarts. Not now, timeout or no internet: the app starts as normal
        and the pop-up reminds the user once it is open."""
        s.b.progress.emit(80, "Checking for updates…"); s._upd_evt.wait(8); u = s._upd
        if not u or s.cfg.get("skip_version") == u.version: return False
        if not s.splash: s._pending_toast = u; return False
        s.b.upd_offer.emit(u.version); s._choice_evt.wait(120)
        if s._choice != "go": s._pending_toast = u; return False
        s.b.progress.emit(0, f"Updating to {u.version}…")
        if s.splash: s.b.upd_dl.emit()
        for attempt in range(3):
            try:
                def prog(d, t): s.b.progress.emit(int(d * 100 / t) if t else 50, f"Updating to {u.version}… {d >> 20} / {t >> 20} MB" if t else f"Updating to {u.version}…")
                path = updater.download(u, prog, lambda: False); s.b.progress.emit(100, "Installing the update…"); time.sleep(0.4); s.b.upd_install.emit(path); return True
            except Exception as e: log(f"start-up update failed ({attempt + 1}/3): " + str(e)[:200]); time.sleep(1.5)
        s._pending_toast = u; s.b.msg.emit("Update failed. Try again from Settings, Updates.", "err", 6000); return False
    def boot_install(s, path):
        try: s.install_update(path)
        except Exception as e:
            log("start-up install failed: " + str(e)[:200])
            if getattr(s, "_upd", None): s.show_update(s._upd)                                      # installer could not start: show the update window
    def _warmup(s, min_seconds):
        """Short start-up only. The big voice model is NOT waited for. The first launch shows a longer welcome animation."""
        t0 = time.time()
        try:
            s.b.progress.emit(15, "Starting…"); import numpy                                        # heavy libraries (ctranslate2, whisper) load only when voice is first used: low memory at start
            s.b.progress.emit(60, "Starting…")
        except Exception: log(traceback.format_exc())
        try:
            if s._boot_update(): return                       # installing an update: the app is about to restart
        except Exception: log(traceback.format_exc())
        # (the offline translation model is NOT preloaded any more: it loads on first use / when the Translate popup opens, and is released when idle)
        s.b.progress.emit(92, "Almost ready…")
        left = min_seconds - (time.time() - t0)
        if left > 0: time.sleep(left)
        s.b.progress.emit(100, "Ready"); time.sleep(0.5); s.b.ready.emit()
    def on_progress(s, pct, text):
        if s.splash: s.splash.progress(pct, text)
        m = getattr(s, "mini", None)
        if m: m.set(pct, i18n.t(text))
    def on_ready(s):
        if s.ready: return
        s.ready = True
        m = getattr(s, "mini", None)
        if m: m.close(); s.mini = None
        if s.splash: sp, s.splash = s.splash, None; sp.finish()
        s.tb.start()
        if s.cfg.get("autostart", True):
            try: settings.set_autostart(True)                                                           # keep the start-with-Windows entry pointing at the current exe
            except Exception: pass          # open bar: always top centre; collapsed: the small pull-tab on the top edge
        s._next_dl()                                                                                # voice models download one after the other in the background; everything else works meanwhile
        if admin.IS_ADMIN_BUILD: QTimer.singleShot(1200, s.open_admin)
        s._enforce()
        QTimer.singleShot(8000, s.ensure_pack)
        if not s.cfg.get("ptt"): QTimer.singleShot(1500, lambda: s.tb.say("Set your push-to-talk key first: Settings, Hotkeys, then Save", "info", 8000))
        cloud.refresh_flags(s.cfg); cloud.ping(s.cfg, "start"); s._hbn = 0; s._hb = QTimer(); s._hb.timeout.connect(s._heartbeat); s._hb.start(300000)          # anonymous 'still running' every 5 min (see cloud.py)
        s._mem_t = QTimer(); s._mem_t.timeout.connect(s._trim_mem); s._mem_t.start(8000); QTimer.singleShot(2500, s._trim_mem)                          # 2.5 GB translation pack: starts by itself a few seconds after the app opens
        if s.cfg.get("auto_update", True):                                                          # the start-up check already ran; keep checking while the app stays open all day
            s._upd_timer = QTimer(); s._upd_timer.timeout.connect(lambda: s.cfg.get("auto_update", True) and s.check_updates()); s._upd_timer.start(updater.POLL_EVERY * 1000)
            if s._pending_toast: u, s._pending_toast = s._pending_toast, None; QTimer.singleShot(1500, lambda: s.show_toast(u))                  # declined or timed out on the start-up screen: remind once the app is open
        if s.cfg.get("first_run", True):
            s.cfg["first_run"] = False; s.cfg["autostart"] = True
            try: settings.set_autostart(True)                                                         # start with Windows: ON by default (can be turned off in Settings)
            except Exception: log(traceback.format_exc())
            s.save(); s.perm = PermissionDialog(s); s.perm.show()
    def _next_dl(s):
        """Start the next missing voice model (Bangla, then English). Runs again when one finishes. Never blocks typing, translating or the toolbar."""
        if s.busy or not s.cfg.get("auto_download", True): return
        for k in ("bn", model_key("en", s.cfg)):
            if not s.engine.have(k) and k not in s.merr: s.ensure_model(k, load=False); return
    def _enforce(s):
        if not features.on("voice_translate") and s.cfg.get("tr_voice"): s.cfg["tr_voice"] = False; s.save()
    def _heartbeat(s):
        s._hbn += 1; cloud.ping(s.cfg, "hb")
        s._enforce()
        if s._hbn % 12 == 0: cloud.refresh_flags(s.cfg)                                              # the 'Coming soon' switches: once an hour
    def _trim_mem(s):
        """While nothing is happening, hand unused memory back to Windows (the number in Task Manager stays small)."""
        if s.state == "idle" and not s.engine.busy and not s.busy: mem.trim()
    def _on_screen(s, p): return any(sc.geometry().contains(QPoint(p[0] + 40, p[1] + 20)) for sc in QGuiApplication.screens())
    def reset_pos(s): s.cfg["pos"] = None; s.tb.move(s.tb.default_pos()); s.save()
    def save(s):
        s.cfg["pos"] = [s.tb.x(), s.tb.y()]; settings.save(s.cfg); s.hook.reload()
        sz = (s.cfg.get("ui_scale", 78), s.cfg.get("tb_w", 100), s.cfg.get("tb_h", 100), s.cfg.get("tb_compact", False))
        if sz != getattr(s, "_scale", None): s._scale = sz; s.tb.apply_scale()                         # only rebuild the toolbar when its size changed
        s.tb.update()
    def quit(s):
        cloud.ping_exit(s.cfg); s.save(); s.hook.stop(); s.cap.hide_now(); s.tb.hide(); s.tb.dock_tab.hide(); s.qapp.quit()
    def tray(s):
        s.tr = QSystemTrayIcon(s.icon); s.tr.setToolTip("Bayannor Kontho"); s.tr.show(); s.tray_menu()
        s.tr.activated.connect(lambda r: r in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick) and s.tb.reveal())          # click the tray icon = the toolbar is back
    def tray_menu(s):
        from .ui import icons, style; I = lambda n: icons.icon(n, "#14251a", 18); T = i18n.t; m = QMenu(); m.setStyleSheet(style.controls(13))
        m.addAction(I("panel-left-close"), T("Show toolbar"), s.tb.reveal); m.addAction(I("keyboard"), T("Keyboard layout chart"), s.open_chart); m.addAction(I("languages"), T("Translator pad"), lambda: s.open_study()); m.addAction(I("history"), T("History"), s.open_history); m.addAction(I("settings"), T("Settings"), s.open_settings)
        if admin.IS_ADMIN_BUILD: m.addAction(I("shield-check"), "Admin", s.open_admin)                      # only in the private admin installer
        m.addAction(I("refresh-cw"), T("Check for updates"), lambda: s.check_updates(True)); m.addAction(I("book-open"), T("How to use Bayannor Kontho"), s.open_guide); m.addSeparator(); m.addAction(I("power"), T("Quit"), s.quit)
        s.tr.setContextMenu(m); s._menu = m
    def set_ui_lang(s, code):
        """Switch the language of the whole app (English / Bangla) and rebuild the open windows."""
        if code not in ("en", "bn") or code == s.cfg.get("ui_lang"): return
        s.cfg["ui_lang"] = code; i18n.set_lang(code); s.save(); s.tray_menu(); s.tb.apply_scale(); s.tb.update()
        page = None
        if s.settings_win: page = s.settings_win.stack.currentIndex(); s.settings_win.close(); s.settings_win = None
        if s.hist_win: s.hist_win.close(); s.hist_win = None
        if getattr(s, "guide_win", None): s.guide_win.close(); s.guide_win = None
        if page is not None:
            s.open_settings()
            if s.settings_win: s.settings_win.grp.button(page).click()
        if s.perm and s.perm.isVisible(): s.perm.close(); s.perm = PermissionDialog(s); s.perm.show()
    def cancel_recording(s):
        """The user changed their mind while recording: throw the recording away, type nothing."""
        if s.state == "proc":                                                                   # close during "Typing…": drop the result, type nothing
            s._gen += 1; s.state = "idle"; s.tb.set_state("idle"); s.tb.hide_bubble(); s.cap.hide_now()
            if s.cfg.get("sounds", True): sounds.play("cancel")
            return
        if s.state != "rec": return
        s._pt.stop()
        try: s.rec.stop()
        except Exception: pass
        s.state = "idle"; s.tb.set_state("idle"); s.tb.hide_bubble(); s.cap.hide_now()
        if s.cfg.get("sounds", True): sounds.play("cancel")

    # ---------- voice models: background download + load ----------
    def cur_key(s): return model_key("bn" if s.cfg["lang"] == "uni" else "en", s.cfg)
    def model_ready(s, key): return key in s.engine.models
    def ensure_model(s, key, manual=False, load=True):
        if not features.on("voice_mode"): return                                                   # nothing is downloaded for a feature that is still under construction
        """Download (if missing) and load a model in the background. Typing/translation keep working meanwhile."""
        if key in s.engine.models or key in s.busy: return
        if not load and s.engine.have(key): return
        if not manual and not s.engine.have(key) and not s.cfg.get("auto_download", True):
            s.tb.say("Voice model not downloaded yet. See Settings, Voice models.", "info", 5000); return
        s.busy.add(key); s.merr.pop(key, None)
        if not s.engine.have(key): s.tb.say(f"Downloading the voice model ({SIZE_TXT[key]}) in the background. Typing and translation work meanwhile.", "info", 7000)
        def run():
            try:
                if load: s.engine.load(key, lambda p, t: s.b.dl.emit(key, p, t))
                else: s.engine.ensure(key, lambda p, t: s.b.dl.emit(key, p, t))                  # just download the file, do not fill RAM
            except Exception as e: log(traceback.format_exc()); s.merr[key] = why(e); s.b.msg.emit("Voice model: " + why(e) + " — try again in Settings", "err", 8000)
            finally: s.busy.discard(key); s.dl_pct.pop(key, None); s.b.models_changed.emit()
        threading.Thread(target=run, daemon=True).start()
    def on_dl(s, key, pct, text): s.dl_pct[key] = pct; s.dl_txt[key] = text; s.refresh_note()
    def refresh_note(s):
        k = s.cur_key()
        if k in s.engine.models: s.tb.set_note("")
        elif k in s.dl_pct: s.tb.set_note(f"Model {s.dl_pct[k]}%" if "Download" in s.dl_txt.get(k, "") else "Loading…")
        elif k in s.merr: s.tb.set_note("Model error")
        else: s.tb.set_note("")
    def model_status(s, key):
        """(kind, text, can_click_download) for the Settings window."""
        if key in s.engine.models: return "ok", "Installed and ready", False
        if key in s.busy:
            p = s.dl_pct.get(key, 0); return "info", (f"Downloading {p}%" if "Download" in s.dl_txt.get(key, "") else "Loading…"), False
        if key in s.merr: return "bad", s.merr[key], True
        if s.engine.have(key): return "ok", "Installed (loads when needed)", False
        return "info", "Not installed", True
    def on_model_choice(s):
        if s.cfg["lang"] == "en": s.ensure_model(s.cur_key(), load=False)
        s.refresh_note()

    # ---------- language ----------
    def set_lang(s, lang):
        if lang == "bl": s.cfg["lang"], s.cfg["layout"] = "uni", "banglish"                       # Banglish = Bangla typing with English letters
        elif lang == "uni":
            s.cfg["lang"] = "uni"
            if s.cfg.get("layout") == "banglish": s.cfg["layout"] = "bijoy"
        else: s.cfg["lang"] = lang
        s.save(); s.ensure_model(s.cur_key(), load=False); s.refresh_note(); s.tb.update()
        cloud.count("language")
        if lang in ("uni", "bl"): s._chart_once(lang)
    def _chart_once(s, lang):
        """The first time Unicode / Banglish is chosen, the full key list opens by itself in its own window (it never takes the typing focus)."""
        flag = "chart_seen_bl" if lang == "bl" else "chart_seen_uni"
        if s.cfg.get(flag): return
        s.cfg[flag] = True; s.save()
        try: s.open_chart(focus=False)
        except Exception: pass
    def on_hotkey(s, name):
        if name == "lang":
            if s.cfg["lang"] == "uni": s.set_lang("en")
            else: s.cfg["lang"] = "uni"; s.save(); s.ensure_model(s.cur_key(), load=False); s.refresh_note(); s.tb.update()        # back to the last Bangla layout (Unicode or Banglish)
            s.tb.say("English" if s.cfg["lang"] == "en" else ("Banglish" if s.cfg.get("layout") == "banglish" else "Unicode Bangla"), "info", 1200)
        elif name == "translate": threading.Thread(target=s._translate_selection, daemon=True).start()
        elif name == "command":                                                                       # quick switch: every voice press is a command <-> voice types text
            if not features.on("voice_commands") or not s.cfg.get("cmd_enable", False): return                          # coming soon
            on = not s.cfg.get("cmd_always"); s.cfg["cmd_always"] = on
            s.save(); s.tb.say("Command mode ON: what you say is a command" if on else "Command mode OFF: voice types text again", "info", 2200)
            if s.settings_win and hasattr(s.settings_win, "cm_on"): s.settings_win.sync_cmd()

    # ---------- voice ----------
    def _same_lang(s):
        """Bangla -> Bangla (same From and To): nothing to translate, just hear it exactly."""
        return s.cfg.get("tr_from") not in (None, "auto") and s.cfg.get("tr_from") == s.cfg.get("tr_to")
    def asr_lang(s):
        if s.cfg.get("tr_voice") and s.cfg["tr_from"] != "auto":
            w = langs.BY[s.cfg["tr_from"]][5]
            if not w: raise RuntimeError("Whisper cannot recognise %s speech. Pick another From language." % langs.name(s.cfg["tr_from"]))
            return w
        return "bn" if s.cfg["lang"] == "uni" else "en"
    def on_ptt_start(s):
        if s.state != "idle": return
        if not features.on("voice_mode"): s.tb.say("Coming soon: under construction", "info", 2500); return          # voice mode is not published yet (an unlocked admin can still use it)
        try: lang = s.asr_lang()
        except Exception as e: s.tb.say(str(e), "err", 5000); return
        key = model_key(lang, s.cfg)
        if key not in s.engine.models and not s.gemini_on():
            s.ensure_model(key)
            if key in s.dl_pct and "Download" in s.dl_txt.get(key, ""): s.tb.say(f"Voice model downloading {s.dl_pct[key]}%. Typing and translation work meanwhile.", "info", 4000); return
            if not s.engine.have(key):
                if key in s.busy: s.tb.say("Voice engine is loading…", "info", 2500)
                else: s.tb.say("Voice model not ready. See Settings, Voice models.", "err", 4000)
                return
            # model is on disk, only not in RAM: it loads WHILE you speak, so you lose no time
        refresh_audio()                       # notice a headset that was plugged in / removed since last time
        try: s.rec.start(pick_mic(s.cfg.get("mic", ""), s.cfg.get("prefer_headset", True)))
        except Exception as e: log(traceback.format_exc()); s.tb.say("Microphone error: " + str(e)[:80], "err", 5000); return
        s.state, s.t0 = "rec", time.time(); s.tb.set_state("rec")
        s._last_partial, s._pbusy, s._partial_off = "", False, False; s.on_cap("listen", "", "", "")
        if False: s._pt.start(1100)                       # Cloud: the words appear while you are still speaking
        if s.cfg.get("sounds", True): sounds.play("start")
        if s.gemini_on(): from . import gemini; gemini.warm(s.cfg["gemini_key"])                          # open the line to Gemini while you speak: the answer starts the moment you let go
        QTimer.singleShot(150, lambda: s.state == "rec" and s.tb.say("", "rec", 0))
    def on_ptt_stop(s, cancel):
        if s.state != "rec": return
        s._pt.stop(); audio = s.rec.stop()
        if cancel or len(audio) < 4800:
            s.state = "idle"; s.tb.set_state("idle"); s.tb.hide_bubble(); s.cap.hide_now()
            if cancel and s.cfg.get("sounds", True): sounds.play("cancel")
            return
        if s.cfg.get("sounds", True): sounds.play("stop")
        s.state = "proc"; s.tb.set_state("proc"); s.tb.say("Typing…", "proc", 0); s._gen += 1
        s.on_cap("proc", s._last_partial, "", "Translating…" if (s.cfg.get("tr_voice") and not s._same_lang()) else "Typing…")
        threading.Thread(target=s._process, args=(audio, s._gen), daemon=True).start()
    def _process(s, audio, gen=None):
        s._tl.gen = gen; s._tl.ok = False
        try:
            if s.cfg.get("tr_voice") and s.gemini_on() and not s._same_lang():                       # FAST PATH: Gemini listens and translates in ONE request
                t0 = time.time()
                try:
                    from . import gemini
                    s.b.msg.emit("Translating…", "proc", 0)
                    out = gemini.transcribe_translate(audio, s.cfg["tr_from"], s.cfg["tr_to"], s.cfg["gemini_key"], s.cfg.get("gemini_model", ""))
                    log(f"voice+translate via gemini {len(audio) / 16000:.1f}s audio -> {time.time() - t0:.1f}s ({len(out or '')} chars)")
                    if out is None: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit("No sound from the microphone. See Settings, Microphone, Test.", "err", 6000); return
                    if not out: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit("Didn't catch that", "info", 1800); return
                    out = clean(out, s.cfg["tr_to"], False, gemini=True); s._cap_final(out, s._last_partial); s._insert(out)
                    if s._tl.ok: history.add("voice+translate", out, "", s.cfg["tr_from"], s.cfg["tr_to"]); cloud.count("voice_translate")
                    return
                except inject.Blocked: raise
                except Exception as e:
                    log("gemini one-step voice translate failed: " + repr(e)[:200])
                    if getattr(e, "fatal", False): s.b.msg.emit(str(e), "err", 6000)               # then the normal two-step path below (Gemini or offline)
            s._via = "offline"; lang = s.asr_lang(); t0 = time.time(); s.engine.hint = commands.vocab(lang) if (s.cfg.get("cmd_enable") and s.cfg.get("cmd_always")) else ""; text = s._asr(audio, lang)
            log(f"{lang} {len(audio) / 16000:.1f}s audio -> {time.time() - t0:.1f}s ({len(text or '')} chars)")      # never write what the user said into the log
            if text is None: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit("No sound from the microphone. See Settings, Microphone, Test.", "err", 6000); return
            if not text: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit("Didn't catch that", "info", 1800); return
            text = clean(text, lang, s.cfg.get("auto_punct", True), gemini=(s._via == "gemini")); orig, kind = "", "voice"
            if s._try_command(text): s.b.cap.emit("hide", "", "", ""); return                                                          # a voice command (open Excel, minimise the browser ...): done, nothing is typed
            if s.cfg.get("tr_voice") and not s._same_lang():
                s.b.msg.emit("Translating…", "proc", 0); src = s.cfg["tr_from"] if s.cfg["tr_from"] != "auto" else (lang if lang in langs.BY else "en")
                if getattr(s._tl, "gen", None) == s._gen: s.b.cap.emit("proc", text, "", "Translating…")                    # what you said shows at once, the translation follows
                orig = text; text, mode = s.translator.translate(text, src, s.cfg["tr_to"]); kind = "voice+translate"; log("translated via " + mode)
            s._cap_final(text, orig); s._insert(text)
            if s._tl.ok: history.add(kind, text, orig, s.cfg["tr_from"] if orig else lang, s.cfg["tr_to"] if orig else ""); cloud.count("voice_translate" if orig else "voice")
        except TranslateError as e: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit(str(e), "err", 7000)
        except inject.Blocked: s.b.cap.emit("hide", "", "", ""); s.b.msg.emit("Can't type into an administrator window. Run Bayannor Kontho as administrator.", "err", 7000)
        except Exception as e: s.b.cap.emit("hide", "", "", ""); log(traceback.format_exc()); s.b.msg.emit("Error: " + (str(e) or e.__class__.__name__)[:80], "err", 6000)
        finally:
            if gen == s._gen: s.b.state.emit("idle" if getattr(s._tl, "ok", False) else "abort"); s.state = "idle"                    # (a cancelled job must not reset a newer recording)
    def _layout_tick(s):
        """Unicode + a language other than Bangla: switch the window you type in to that language's Windows layout (and back to English when you leave)."""
        try:
            from .keyboard import languages
            want = languages.klid(s.cfg.get("uni_lang", "bn")) if (s.cfg.get("lang") == "uni" and s.cfg.get("layout") != "banglish") else None
            hwnd = inject.fg_window()
            if not hwnd or inject.fg_is_self(): return
            cur = s._lay.get(hwnd)
            if want and cur != want: inject.set_layout(want); s._lay[hwnd] = want
            elif not want and cur and cur != languages.HOME: inject.set_layout(languages.HOME); s._lay[hwnd] = languages.HOME
            if len(s._lay) > 200: s._lay.clear()
        except Exception: pass
    def on_state(s, st):
        """Thread-safe state changes from the worker. "abort" = the job failed or was cancelled: the voice orb leaves without the green tick."""
        if st == "abort": st = "idle"
        s.tb.set_state(st)
    # ---------- live caption card (switched off: the voice orb replaces it) ----------
    def on_cap(s, kind, main, sub, label): return
    def _cap_final(s, main, sub):
        if getattr(s._tl, "gen", None) == s._gen: s.b.cap.emit("final", main, sub, "Done")
    def _partial_tick(s):
        """While the key is held (Cloud mode): send what has been said so far to Gemini and show it. One request at a time; one failure stops the live text for this recording."""
        if s.state != "rec": s._pt.stop(); return
        if s._pbusy or s._partial_off: return
        a = s.rec.snapshot()
        if len(a) < 14400 or len(a) > 16000 * 50: return                                          # under ~1 s: nothing yet; very long: wait for the final
        s._pbusy = True
        def run():
            try:
                from . import gemini
                key, mdl = s.cfg["gemini_key"], s.cfg.get("gemini_model", "")
                out = gemini.transcribe(a, (s.cfg["tr_from"] if s.cfg["tr_from"] != "auto" else "en") if s.cfg.get("tr_voice") else s.asr_lang(), key, mdl, live=True)          # live line = your own words (translation follows on release)
                if out: s.b.cap.emit("partial", out, "", "")
            except Exception as e: log("live caption stopped: " + repr(e)[:120]); s._partial_off = True
            finally: s._pbusy = False
        threading.Thread(target=run, daemon=True).start()
    def _try_command(s, text):
        """True = the sentence was meant as a voice command and has been handled (it is not typed). Never logs what you said."""
        if not features.on("voice_commands") or not s.cfg.get("cmd_enable", False) or s.cfg.get("tr_voice"): return False                # OFF until you turn it on in Settings
        always = bool(s.cfg.get("cmd_always")); cmd = commands.parse(text, s.cfg.get("cmd_name", ""), need_wake=not always, pending=commands.pending())
        if cmd is None: return False                                                                  # ordinary dictation
        if getattr(s._tl, "gen", None) != s._gen: return True                                         # cancelled while it was being understood
        if cmd == commands.UNKNOWN: s.b.msg.emit(i18n.t("Not understood:") + " " + text.strip()[:48], "info", 3500); return True             # shows what was heard; it is never saved
        msg, kind = commands.run(cmd); s.b.msg.emit(msg, kind, 3500); return True
    def edit_apps(s):
        try: os.startfile(commands.ensure_apps_file())
        except Exception: log(traceback.format_exc())
    def cloud(s): return s.cfg.get("mode") == "cloud"
    def gemini_on(s): return s.cloud() and bool(s.cfg.get("gemini_key"))
    def set_mode(s, mode):
        """Cloud (Gemini API) or Offline (this computer only). Offline = no internet used for voice or translation."""
        if mode not in ("cloud", "offline"): return
        s.cfg["mode"] = mode; s.save(); s.tb.update()
        if mode == "offline": s.ensure_model(s.cur_key(), load=False)                  # download if missing; loads into RAM when you speak
        elif not s.cfg.get("gemini_key"): s.tb.say("Cloud mode needs a Gemini key. Settings, Gemini AI.", "err", 6000); return
        else: from . import gemini; gemini.warm(s.cfg["gemini_key"])
        s.tb.say("Cloud mode (Gemini)" if mode == "cloud" else "Offline mode", "info", 1600)
        if s.settings_win: s.settings_win.sync_mode()
    def _asr(s, audio, lang):
        """Cloud mode: Gemini (if it fails, the offline model takes over when it is ready). Offline mode: the Whisper model only, no internet."""
        if s.cloud():
            if not s.cfg.get("gemini_key"): s.b.msg.emit("Cloud mode needs a Gemini key. Settings, Gemini AI.", "err", 6000)
            else:
                try:
                    from . import gemini
                    t = gemini.transcribe(audio, lang, s.cfg["gemini_key"], s.cfg.get("gemini_model", "")); log("asr via gemini"); s._via = "gemini"; return t
                except Exception as e:
                    log("gemini asr failed: " + repr(e)[:200])
                    if getattr(e, "fatal", False): s.b.msg.emit(str(e), "err", 6000)
        key = model_key(lang, s.cfg)
        if key not in s.engine.models and s.engine.have(key):
            try: s.engine.load(key)                                                      # waits for the background load started when the key was pressed
            except Exception as e: raise TranslateError(why(e))
        if key not in s.engine.models: raise TranslateError("Gemini is not reachable and the offline voice model is not ready. See Settings, Voice models." if s.cloud() else "The offline voice model is not ready yet. See Settings, Voice models.")
        return s.engine.transcribe(audio, lang)
    def _insert(s, text):
        if getattr(s._tl, "gen", None) != s._gen: return                                  # cancelled by the user
        if inject.foreground_blocked(): raise inject.Blocked()
        inject.paste(text); s._tl.ok = True; s.b.msg.emit("Done", "info", 700)

    # ---------- translate selected text ----------
    def _translate_selection(s):
        cloud.count("translate")
        """Hotkey on selected text. In a text box (a caret exists) the translation replaces the text; on web pages and other read-only text it
        appears in a card above the selection. Settings, Translation can force one or the other."""
        old = None; t0 = time.time()
        try:
            if inject.foreground_blocked(): raise inject.Blocked()
            caret, rect = inject.caret_info()
            text, old = inject.copy_selection()
            if not text.strip(): s.b.msg.emit("Select some text first, then press the hotkey", "info", 3000); return
            s.b.msg.emit("Translating…", "proc", 0)
            out, mode = s.translator.translate(text, s.cfg["tr_from"], s.cfg["tr_to"]); log(f"selection translated via {mode}")
            how = s.cfg.get("tr_selection", "auto")
            history.add("selection+translate", out, text, s.cfg["tr_from"], s.cfg["tr_to"])
            if how == "replace" or (how == "auto" and caret):
                inject.paste(out, restore=False); s.b.msg.emit("Translated to " + langs.name(s.cfg["tr_to"]), "info", 1400)
            else:
                src = s.cfg["tr_from"]
                if src == "auto":
                    try: src = translate_mod.detect(text) or "auto"
                    except Exception: src = "auto"
                s.b.msg.emit("", "info", 1); s.b.tr_card.emit((text, out, src, s.cfg["tr_to"], mode, bool(caret), rect))
        except TranslateError as e: s.b.msg.emit(str(e), "err", 7000)
        except inject.Blocked: s.b.msg.emit("Can't reach an administrator window. Run Bayannor Kontho as administrator.", "err", 7000)
        except Exception as e: log(traceback.format_exc()); s.b.msg.emit("Error: " + (str(e) or e.__class__.__name__)[:80], "err", 6000)
        finally:
            if old is not None:
                time.sleep(0.4)
                if s.hook.copy_t < t0: inject.restore_clipboard(old)
    def show_tr_chip(s, x, y):
        """Right-click somewhere: show the small Translate chip. Nothing is copied until the user clicks it (so no app is disturbed)."""
        if not s.ready or s.state != "idle": return
        try:
            if getattr(s, "chip", None): s.chip.close()
        except Exception: pass
        s.chip = TranslateChip(x, y, dock=(s.tb.dock_tab if s.tb.cfg.get("collapsed") or not s.tb.isVisible() else s.tb.chip_anchor())); s.chip.clicked.connect(lambda: threading.Timer(0.25, lambda: threading.Thread(target=s._translate_selection, daemon=True).start()).start())
    def on_select_end(s, x, y, ib=False):
        """The user dragged / double-clicked and let go of the mouse. 'button' (default): if text really is selected, the small Translate button
        appears at once. 'auto': the translation card appears by itself. 'off': nothing. (Works with a mouse and with a laptop touch pad.)"""
        how = s.cfg.get("tr_select", "button")
        if how == "off" or not s.ready or s.state != "idle": return
        if how == "auto": threading.Timer(0.2, lambda: threading.Thread(target=s._translate_selection, daemon=True).start()).start(); return
        now = time.time()
        if now - getattr(s, "_probe_t", 0) < 0.5 or getattr(s, "_probing", False): return
        s._probe_t = now
        def probe():
            s._probing = True; old = None; t0 = time.time()
            try:
                time.sleep(0.15)
                if inject.fg_is_self() or inject.fg_noprobe() or inject.foreground_blocked(): return
                text, old = inject.copy_selection(0.5, auto=True, copied=lambda: s.hook.copy_t)
                log(f"select probe: ibeam={ib} text={len(text.strip())}")
                if text.strip(): s.b.rclick.emit(x, y)
            except Exception: log(traceback.format_exc())
            finally:
                if old is not None and s.hook.copy_t < t0: inject.restore_clipboard(old)          # if you pressed Ctrl+C yourself, your copy stays
                s._probing = False
        threading.Thread(target=probe, daemon=True).start()
    def show_tr_card(s, d):
        text, out, src, tgt, mode, can_replace, rect = d
        if rect is None: pt = QCursor.pos(); rect = (pt.x(), pt.y() - 8, 1, 18)
        if getattr(s, "tr_card_win", None):
            try: s.tr_card_win.close()
            except Exception: pass
        w = TranslateCard(text, out, src, tgt, mode, can_replace, rect, s.cfg, translate=s.translator.translate); s.tr_card_win = w; w.destroyed.connect(lambda *_: s.save())
        w.replace.connect(lambda t: threading.Timer(0.25, lambda: inject.paste(t, restore=False)).start()); w.study.connect(lambda o, a, b: s.open_study(o, a, b))
        w.show(); w.raise_(); w.activateWindow()
    def soon(s): s.tb.say("Coming soon: this part is still being built", "info", 3000)
    def open_study(s, text=None, src=None, tgt=None):
        cloud.count("pad")
        if not features.on("translator_pad"): return s.soon()
        if not getattr(s, "study_win", None): s.study_win = StudyPad(s)
        if text: s.study_win.set_text(text, src if src != "auto" else None, tgt)
        else: s.study_win.show(); s.study_win.raise_(); s.study_win.activateWindow()

    # ---------- updates (GitHub releases) ----------
    def check_updates(s, manual=False):
        if manual: cloud.count("update_check")
        """Background check. Automatic checks stay silent unless a new version exists; manual ones always answer."""
        if getattr(s, "_checking", False): return
        s._checking = True
        def run():
            try:
                u = updater.check(); s.cfg["last_update_check"] = time.time(); settings.save(s.cfg)
                if u: (s.b.upd_found if manual else s.b.upd_toast).emit(u)
                elif manual: s.b.upd_msg.emit(f"You already have the latest version ({updater.VERSION}).")
            except updater.UpdateError as e:
                log("update check: " + str(e))
                if manual: s.b.upd_msg.emit("Could not check for updates: " + str(e))
            except Exception: log(traceback.format_exc()); manual and s.b.upd_msg.emit("Could not check for updates.")
            finally: s._checking = False
        threading.Thread(target=run, daemon=True).start()
    def show_update(s, u):
        """'What's new' window (opened by Check for updates, or by the pop-up's Update now)."""
        if s.upd_win: s.upd_win.raise_(); return
        s.upd_win = UpdateDialog(s, u, required=False, autostart=getattr(s, "_toast_go", False)); s._toast_go = False
        s.upd_win.show(); s.upd_win.raise_(); s.upd_win.activateWindow()
    def show_toast(s, u):
        """Pop-up card with a chime in the corner of the screen. Not shown twice within 2 hours for the same version, never for a skipped one."""
        if s.upd_win or s.upd_toast_win or s.cfg.get("skip_version") == u.version: return
        if time.time() - s._toast_seen.get(u.version, 0) < 7200: return
        s._toast_seen[u.version] = time.time()
        w = UpdateToast(u, play_sound=s.cfg.get("sounds", True)); s.upd_toast_win = w
        w.go.connect(lambda x: (setattr(s, "_toast_go", True), s.show_update(x))); w.destroyed.connect(lambda *_: setattr(s, "upd_toast_win", None))
    def install_update(s, path):
        """Called by the update window once the installer is downloaded and verified: start it, then close Bayannor Kontho."""
        updater.install_and_restart(path); log("update installer started: " + path); s.quit()

    # ---------- windows ----------
    def open_history(s):
        cloud.count("history")
        if not features.on("history"): return s.soon()
        if not s.hist_win: s.hist_win = HistoryWindow()
        s.hist_win.show(); s.hist_win.raise_(); s.hist_win.activateWindow()
    def open_guide(s):
        from .ui.guide import GuideWindow
        if not getattr(s, "guide_win", None): s.guide_win = GuideWindow()
        s.guide_win.show(); s.guide_win.raise_(); s.guide_win.activateWindow()
    def open_settings(s):
        cloud.count("settings")
        if not s.settings_win:
            try:
                s.settings_win = SettingsWindow(s.cfg, s); s.settings_win.changed.connect(s.save)
            except Exception as e:
                s.settings_win = None; log(traceback.format_exc()); s.tb.say("Settings could not open: " + (str(e) or e.__class__.__name__)[:70], "err", 6000); return
            s.b.captured.connect(lambda c: s.settings_win and s.cap_key and (s.settings_win.captured(s.cap_key, c), setattr(s, "cap_key", None)))
        if not s.tb.cfg.get("collapsed"): s.tb.set_collapsed(True)                                  # the bar tucks away to the right edge while Settings is open
        w = s.settings_win
        if w.isMinimized(): w.showNormal()
        w.show(); w.raise_(); w.activateWindow()
    def refresh_gates(s):
        """A 'Coming soon' switch or the admin lock changed: redraw Settings and make sure a closed feature is not left switched on."""
        if not features.on("voice_translate") and s.cfg.get("tr_voice"): s.cfg["tr_voice"] = False; s.save(); s.tb.update()
        if s.settings_win and s.settings_win.isVisible(): s.rebuild_settings()
        elif s.settings_win: s.settings_win.deleteLater(); s.settings_win = None
    def open_admin(s):
        if not admin.IS_ADMIN_BUILD: return
        from .ui.admin_win import AdminWindow
        if not getattr(s, "admin_win", None): s.admin_win = AdminWindow(s.cfg, s)
        w = s.admin_win; w.show(); w.raise_(); w.activateWindow()
    def rebuild_settings(s, idx=None):
        """Admin unlocked or locked: build the Settings window again so every page shows the right thing."""
        w = s.settings_win
        if w: w.hide(); w.deleteLater(); s.settings_win = None
        s.open_settings()
        if idx is not None and s.settings_win and s.settings_win.grp.button(idx): s.settings_win.grp.button(idx).click()
    def open_chart(s, focus=True):
        cloud.count("keys")
        want = BanglishGuide if s.cfg.get("layout") == "banglish" else BijoyGuide
        if not isinstance(getattr(s, "chart", None), want): s.chart = BanglishGuide() if want is BanglishGuide else BijoyGuide(s.cfg)
        if not focus: from PyQt6.QtCore import Qt; s.chart.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        s.chart.show()
        if focus: s.chart.raise_(); s.chart.activateWindow()
        s.chart.update()
    def edit_layout(s):
        path = os.path.join(settings.DATA, "layout.json")
        if not os.path.isfile(path):
            os.makedirs(settings.DATA, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write('{\n "_help": "Change a key: put the US key letter and 4 values [normal, shift, AltGr, AltGr+shift]. Save, then change any setting (or restart Bayannor Kontho).",\n "_example": {"f": ["\u09be", "\u0985", "", ""]}\n}\n')
        try: os.startfile(path)
        except Exception: pass
    def begin_capture(s, key): s.cap_key = key; s.hook.capture()
    def on_captured(s, chord): pass
    def set_autostart(s, on): settings.set_autostart(on)
    def elevated_issue(s):
        try: return inject.foreground_blocked()
        except Exception: return False
    def open_mic_settings(s):
        try: os.startfile("ms-settings:privacy-microphone")
        except Exception: QDesktopServices.openUrl(QUrl("ms-settings:privacy-microphone"))
    # ---------- the offline translation pack (about 2.5 GB): downloaded by itself, once ----------
    def pack_status(s):
        """(kind, text, percent or None, can_click) for Settings, Translation."""
        if translate_mod.nllb_path(): return "ok", "Offline translation pack installed. It works without internet.", None, False
        if getattr(s, "pack_busy", False): return "info", f"Downloading the translation pack… {getattr(s, 'pack_pct', 0)}%. It keeps going in the background; everything else works meanwhile.", getattr(s, "pack_pct", 0), False
        if getattr(s, "pack_err", ""): return "bad", "Download stopped: " + s.pack_err, None, True
        return "info", "Offline translation pack not installed yet.", None, True
    def ensure_pack(s, manual=False):
        """Download the offline translation pack in the background the first time (resumes if the internet drops, and is never downloaded twice:
        once model.bin is on disk this does nothing). It waits until the voice model has finished, so the two do not fight for the connection."""
        if translate_mod.nllb_path() or getattr(s, "pack_busy", False): return
        if not manual and not s.cfg.get("auto_download", True): return
        if not manual:
            try:
                import shutil; os.makedirs(settings.DATA, exist_ok=True)
                if shutil.disk_usage(settings.DATA).free < 8 * 1024 ** 3: return                 # small disk: never fill it silently (the pack is 2.5 GB); the user can still start it from Settings
            except Exception: pass
        s.pack_busy, s.pack_pct, s.pack_err = True, 0, ""
        def run():
            try:
                if not manual:
                    while s.busy: time.sleep(3)                                   # voice model first
                s.b.msg.emit("Downloading the translation pack (about 2.5 GB) in the background. You can keep working.", "info", 7000)
                last = [-1]
                def cb(done, total, name):
                    p = int(done * 100 / max(1, total)) if done < total else 99; s.pack_pct = p
                    if p != last[0] and p % 5 == 0: last[0] = p; s.b.models_changed.emit()
                err = None
                for attempt in range(4):                                          # no internet for a moment? wait and continue where it stopped
                    try: download_offline_pack(cb); err = None; break
                    except Exception as e: err = e; log(traceback.format_exc()); time.sleep(20)
                if err: s.pack_err = why(err); s.b.msg.emit("Translation pack: " + why(err) + ". It will try again next time.", "err", 8000)
                else:
                    s.b.msg.emit("Translation pack ready. Translating now also works offline.", "info", 5000)
                    pass
            finally: s.pack_busy = False; s.b.models_changed.emit()
        threading.Thread(target=run, daemon=True).start()
    def download_pack(s, sig=None): s.ensure_pack(manual=True)

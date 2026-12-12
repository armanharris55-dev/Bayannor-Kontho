"""Wires everything together: hook -> recorder -> Whisper -> (translate) -> text at the cursor.
Start-up is instant: the voice model downloads/loads in the BACKGROUND while typing and translation already work."""
import os, sys, threading, time, traceback
from PyQt6.QtCore import QObject, pyqtSignal, QTimer, QPoint, QUrl
from PyQt6.QtGui import QDesktopServices, QGuiApplication
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QMessageBox
from . import settings, history, updater
from .settings import log
from .audio import Recorder, refresh as refresh_audio, pick as pick_mic
from .stt import Engine, clean, model_key, SIZE_TXT
from .translate import Translator, TranslateError, download_offline_pack, langs
from .keyboard import Hook, inject
from .hf import why
from .i18n import t, set_lang as _set_ui_lang
from . import BRAND
from .ui.theme import app_icon
from .ui.splash import Splash
from .ui.toolbar import Toolbar
from .ui.settings_win import SettingsWindow, PermissionDialog
from .ui.history_win import HistoryWindow
from .ui.chart_win import LayoutChart
from .ui.update_dlg import UpdateDialog

class Bridge(QObject):
    ptt_start = pyqtSignal(); ptt_stop = pyqtSignal(bool); hotkey = pyqtSignal(str); captured = pyqtSignal(str)
    level = pyqtSignal(float); msg = pyqtSignal(str, str, int); state = pyqtSignal(str)
    progress = pyqtSignal(int, str); ready = pyqtSignal(); dl = pyqtSignal(str, int, str); models_changed = pyqtSignal()
    upd_found = pyqtSignal(object); upd_msg = pyqtSignal(str)

class HookCB:
    def __init__(s, b): s.b = b
    def ptt_start(s): s.b.ptt_start.emit()
    def ptt_stop(s, cancel): s.b.ptt_stop.emit(bool(cancel))
    def hotkey(s, n): s.b.hotkey.emit(n)
    def captured(s, c): s.b.captured.emit(c)

class July36:
    def __init__(s, qapp):
        s.qapp, s.cfg, s.b = qapp, settings.load(), Bridge()
        _set_ui_lang(s.cfg.get("ui_lang", "en")); s.engine, s.translator = Engine(s.cfg), Translator(s.cfg)
        s.rec = Recorder(lambda v: s.b.level.emit(v)); s.state = "idle"; s.t0 = 0.0; s.cap_key = None; s.ready = False
        s.splash = s.settings_win = s.perm = s.hist_win = s.upd_win = None
        s.busy, s.dl_pct, s.dl_txt, s.merr = set(), {}, {}, {}          # model download/load state
        s.hook = Hook(HookCB(s.b), s.cfg); s.tb = Toolbar(s.cfg); s.icon, s.pix = app_icon()
        b = s.b
        b.ptt_start.connect(s.on_ptt_start); b.ptt_stop.connect(s.on_ptt_stop); b.hotkey.connect(s.on_hotkey); b.captured.connect(s.on_captured)
        b.level.connect(s.tb.push_level); b.msg.connect(lambda m, k, ms: s.tb.say(m, k, ms)); b.state.connect(s.tb.set_state)
        b.progress.connect(s.on_progress); b.ready.connect(s.on_ready); b.dl.connect(s.on_dl); b.models_changed.connect(s.refresh_note)
        b.upd_found.connect(s.show_update); b.upd_msg.connect(lambda m: QMessageBox.information(None, f"{BRAND} — {t('Updates')}", m))
        s.tb.lang_changed.connect(s.set_lang); s.tb.translate_changed.connect(s.save); s.tb.settings_req.connect(s.open_settings)
        s.tb.history_req.connect(s.open_history); s.tb.moved.connect(s.save); s.tb.quit_req.connect(s.quit); s.tb.autohide_changed.connect(s.save)
        s.tray()

    # ---------- start / stop ----------
    def start(s):
        s.hook.start(); first = s.cfg.get("first_run", True)
        if s.cfg.get("splash", True): s.splash = Splash(first_run=first); s.splash.skipped.connect(s.on_ready)
        threading.Thread(target=s._warmup, args=(3.2 if first else 1.6,), daemon=True).start()
    def _warmup(s, min_seconds):
        """Short start-up only. The big voice model is NOT waited for. The first launch shows a longer welcome animation."""
        t0 = time.time()
        try:
            s.b.progress.emit(15, "Starting…"); import numpy
            s.b.progress.emit(40, "Starting…"); import ctranslate2
            s.b.progress.emit(75, "Starting…"); import faster_whisper
        except Exception: log(traceback.format_exc())
        s.b.progress.emit(92, "Almost ready…")
        left = min_seconds - (time.time() - t0)
        if left > 0: time.sleep(left)
        s.b.progress.emit(100, "Ready"); time.sleep(0.5); s.b.ready.emit()
    def on_progress(s, pct, text):
        if s.splash: s.splash.progress(pct, text)
    def on_ready(s):
        if s.ready: return
        s.ready = True
        if s.splash: sp, s.splash = s.splash, None; sp.finish()
        p = s.cfg.get("pos"); s.tb.move(QPoint(*p) if p and s._on_screen(p) else s.tb.default_pos()); s.tb.show(); s.tb.fade_in()
        s.ensure_model(s.cur_key())
        if s.cfg.get("auto_update", True) and updater.due(s.cfg): QTimer.singleShot(10000, s.check_updates)      # quietly, a few seconds after start
        if s.cfg.get("first_run", True):
            s.cfg["first_run"] = False; s.save(); s.perm = PermissionDialog(s); s.perm.show()
    def _on_screen(s, p): return any(sc.geometry().contains(QPoint(p[0] + 40, p[1] + 20)) for sc in QGuiApplication.screens())
    def reset_pos(s): s.cfg["pos"] = None; s.tb.move(s.tb.default_pos()); s.save()
    def save(s):
        s.cfg["pos"] = [s.tb.x(), s.tb.y()]; settings.save(s.cfg); s.hook.reload()
        key = (s.cfg.get("ui_scale", 78), s.cfg.get("ptt"), s.cfg.get("ui_lang", "en"))
        if key != getattr(s, "_lay", None): s._lay = key; s.tb.apply_scale()      # only rebuild the toolbar when its size / key label / language changed
        s.tb.update()
    def quit(s):
        s.save(); s.hook.stop(); s.tb.hide(); s.qapp.quit()
    def tray(s):
        s.tr = getattr(s, "tr", None) or QSystemTrayIcon(s.icon); s.tr.setToolTip(BRAND); m = QMenu()
        m.addAction(t("Show"), lambda: (s.tb.reveal(), s.tb.show())); m.addAction(t("History"), s.open_history); m.addAction(t("Settings"), s.open_settings); m.addAction(t("Check for updates"), lambda: s.check_updates(True)); m.addSeparator(); m.addAction(t("Quit"), s.quit)
        s.tr.setContextMenu(m); s.tr.show(); s._menu = m
    def set_ui_lang(s, code):
        """Switch the interface between English and Bangla (toolbar, tray, Settings)."""
        s.cfg["ui_lang"] = code; _set_ui_lang(code); settings.save(s.cfg); s.save(); s.tray()
        if s.settings_win:
            page = s.settings_win.page_index(); old, s.settings_win = s.settings_win, None; old.close(); s.open_settings(); s.settings_win.go(page)

    # ---------- voice models: background download + load ----------
    def cur_key(s): return model_key("bn" if s.cfg["lang"] == "uni" else "en", s.cfg)
    def model_ready(s, key): return key in s.engine.models
    def ensure_model(s, key, manual=False):
        """Download (if missing) and load a model in the background. Typing/translation keep working meanwhile."""
        if key in s.engine.models or key in s.busy: return
        if not manual and not s.engine.have(key) and not s.cfg.get("auto_download", True):
            s.tb.say(t("Voice model not downloaded yet — see Settings > Voice models"), "info", 5000); return
        s.busy.add(key); s.merr.pop(key, None)
        if not s.engine.have(key): s.tb.say(t("Downloading the voice model ({size}) in the background. Typing and translation work meanwhile.").format(size=SIZE_TXT[key]), "info", 7000)
        def run():
            try: s.engine.load(key, lambda p, t: s.b.dl.emit(key, p, t))
            except Exception as e: log(traceback.format_exc()); s.merr[key] = why(e); s.b.msg.emit(t("Voice model:") + " " + why(e) + " — " + t("retry in Settings"), "err", 8000)
            finally: s.busy.discard(key); s.dl_pct.pop(key, None); s.b.models_changed.emit()
        threading.Thread(target=run, daemon=True).start()
    def on_dl(s, key, pct, text): s.dl_pct[key] = pct; s.dl_txt[key] = text; s.refresh_note()
    def refresh_note(s):
        k = s.cur_key()
        if k in s.engine.models: s.tb.set_note("")
        elif k in s.dl_pct: s.tb.set_note(f"↓ {s.dl_pct[k]}%" if "Download" in s.dl_txt.get(k, "") else "loading…")
        elif k in s.merr: s.tb.set_note("✗ model")
        else: s.tb.set_note("")
    def model_status(s, key):
        """(text, can_click_download, kind) for the Settings window; kind = ok | busy | err | off"""
        if key in s.engine.models: return t("Installed and ready"), False, "ok"
        if key in s.busy:
            p = s.dl_pct.get(key, 0); return (t("Downloading {p}%").format(p=p) if "Download" in s.dl_txt.get(key, "") else t("Loading…")), False, "busy"
        if key in s.merr: return s.merr[key], True, "err"
        if s.engine.have(key): return t("Installed (loads when needed)"), True, "ok"
        return t("Not installed"), True, "off"
    def on_model_choice(s):
        if s.cfg["lang"] == "en": s.ensure_model(s.cur_key())
        s.refresh_note()

    # ---------- language ----------
    def set_lang(s, lang):
        s.cfg["lang"] = lang; s.save(); s.ensure_model(s.cur_key()); s.refresh_note()
    def on_hotkey(s, name):
        if name == "lang": s.set_lang("en" if s.cfg["lang"] == "uni" else "uni"); s.tb.say(t("Unicode (Bangla)") if s.cfg["lang"] == "uni" else t("English"), "info", 1200)
        elif name == "translate": threading.Thread(target=s._translate_selection, daemon=True).start()

    # ---------- voice ----------
    def asr_lang(s):
        if s.cfg.get("tr_voice") and s.cfg["tr_from"] != "auto":
            w = langs.BY[s.cfg["tr_from"]][5]
            if not w: raise RuntimeError(t("Speech recognition does not support {lang}. Pick another From language.").format(lang=langs.name(s.cfg["tr_from"])))
            return w
        return "bn" if s.cfg["lang"] == "uni" else "en"
    def on_ptt_start(s):
        if s.state != "idle": return
        try: lang = s.asr_lang()
        except Exception as e: s.tb.say(str(e), "err", 5000); return
        key = model_key(lang, s.cfg)
        if key not in s.engine.models:
            s.ensure_model(key)
            if key in s.dl_pct and "Download" in s.dl_txt.get(key, ""): s.tb.say(t("Voice model downloading {p}% — typing & translation work meanwhile").format(p=s.dl_pct[key]), "info", 4000)
            elif key in s.busy: s.tb.say(t("Voice engine is loading…"), "info", 2500)
            else: s.tb.say(t("Voice model not ready — see Settings > Voice models"), "err", 4000)
            return
        refresh_audio()                       # notice a headset that was plugged in / removed since last time
        try: s.rec.start(pick_mic(s.cfg.get("mic", ""), s.cfg.get("prefer_headset", True)))
        except Exception as e: log(traceback.format_exc()); s.tb.say(t("Microphone error:") + " " + str(e)[:80], "err", 5000); return
        s.state, s.t0 = "rec", time.time(); s.tb.set_state("rec")
        QTimer.singleShot(150, lambda: s.state == "rec" and s.tb.say(t("Recording…"), "rec", 0))
    def on_ptt_stop(s, cancel):
        if s.state != "rec": return
        audio = s.rec.stop()
        if cancel or len(audio) < 4800:
            s.state = "idle"; s.tb.set_state("idle"); s.tb.hide_bubble(); return
        s.state = "proc"; s.tb.set_state("proc"); s.tb.say(t("Processing…"), "info", 0)
        threading.Thread(target=s._process, args=(audio,), daemon=True).start()
    def _process(s, audio):
        try:
            lang = s.asr_lang(); t0 = time.time(); text = s.engine.transcribe(audio, lang)
            log(f"{lang} {len(audio) / 16000:.1f}s audio -> {time.time() - t0:.1f}s: {text!r}")
            if text is None: s.b.msg.emit(t("No sound from the microphone — Settings > Microphone > Test"), "err", 6000); return
            if not text: s.b.msg.emit(t("Didn't catch that"), "info", 1800); return
            text = clean(text, lang, s.cfg.get("auto_punct", True)); orig, kind = "", "voice"
            if s.cfg.get("tr_voice"):
                s.b.msg.emit(t("Translating…"), "info", 0); src = s.cfg["tr_from"] if s.cfg["tr_from"] != "auto" else (lang if lang in langs.BY else "en")
                orig = text; text, mode = s.translator.translate(text, src, s.cfg["tr_to"]); kind = "voice+translate"; log("translated via " + mode)
            s._insert(text); history.add(kind, text, orig, s.cfg["tr_from"] if orig else lang, s.cfg["tr_to"] if orig else "")
        except TranslateError as e: s.b.msg.emit(str(e), "err", 7000)
        except inject.Blocked: s.b.msg.emit(t("Can't type into an administrator window. Run the app as administrator."), "err", 7000)
        except Exception as e: log(traceback.format_exc()); s.b.msg.emit(t("Error:") + " " + (str(e) or e.__class__.__name__)[:80], "err", 6000)
        finally: s.b.state.emit("idle"); s.state = "idle"
    def _insert(s, text):
        if inject.foreground_blocked(): raise inject.Blocked()
        inject.paste(text); s.b.msg.emit("✓", "info", 600)

    # ---------- translate selected text ----------
    def _translate_selection(s):
        old = None
        try:
            if inject.foreground_blocked(): raise inject.Blocked()
            text, old = inject.copy_selection()
            if not text.strip(): s.b.msg.emit(t("Select some text first, then press the hotkey"), "info", 3000); return
            s.b.msg.emit(t("Translating…"), "info", 0)
            out, mode = s.translator.translate(text, s.cfg["tr_from"], s.cfg["tr_to"]); log(f"selection translated via {mode}")
            inject.paste(out, restore=False); s.b.msg.emit("✓ " + langs.name(s.cfg["tr_to"]), "info", 1200)
            history.add("selection+translate", out, text, s.cfg["tr_from"], s.cfg["tr_to"])
        except TranslateError as e: s.b.msg.emit(str(e), "err", 7000)
        except inject.Blocked: s.b.msg.emit(t("Can't reach an administrator window. Run the app as administrator."), "err", 7000)
        except Exception as e: log(traceback.format_exc()); s.b.msg.emit(t("Error:") + " " + (str(e) or e.__class__.__name__)[:80], "err", 6000)
        finally:
            if old is not None: time.sleep(0.4); inject.restore_clipboard(old)

    # ---------- updates (GitHub releases) ----------
    def check_updates(s, manual=False):
        """Background check. Automatic checks stay silent unless a new version exists; manual ones always answer."""
        if getattr(s, "_checking", False): return
        s._checking = True
        def run():
            try:
                u = updater.check(); s.cfg["last_update_check"] = time.time(); settings.save(s.cfg)
                if u and (manual or u.version != s.cfg.get("skip_version")): s.b.upd_found.emit(u)
                elif manual: s.b.upd_msg.emit(t("You already have the latest version ({v}).").format(v=updater.VERSION))
            except updater.UpdateError as e:
                log("update check: " + str(e))
                if manual: s.b.upd_msg.emit(t("Could not check for updates:") + " " + str(e))
            except Exception: log(traceback.format_exc()); manual and s.b.upd_msg.emit(t("Could not check for updates."))
            finally: s._checking = False
        threading.Thread(target=run, daemon=True).start()
    def show_update(s, u):
        if s.upd_win: s.upd_win.raise_(); return
        s.upd_win = UpdateDialog(s, u); s.upd_win.show(); s.upd_win.raise_(); s.upd_win.activateWindow()
    def install_update(s, path):
        """Called by the update window once the installer is downloaded and verified: start it, then close July 36."""
        updater.install_and_restart(path); log("update installer started: " + path); s.quit()

    # ---------- windows ----------
    def open_history(s):
        if not s.hist_win: s.hist_win = HistoryWindow()
        s.hist_win.show(); s.hist_win.raise_(); s.hist_win.activateWindow()
    def open_settings(s):
        if not s.settings_win:
            s.settings_win = SettingsWindow(s.cfg, s); s.settings_win.changed.connect(s.save)
            s.b.captured.connect(lambda c: s.settings_win and s.cap_key and (s.settings_win.captured(s.cap_key, c), setattr(s, "cap_key", None)))
        s.settings_win.show(); s.settings_win.raise_(); s.settings_win.activateWindow()
    def open_chart(s):
        if not getattr(s, "chart", None): s.chart = LayoutChart()
        s.chart.show(); s.chart.raise_(); s.chart.activateWindow(); s.chart.update()
    def edit_layout(s):
        path = os.path.join(settings.DATA, "layout.json")
        if not os.path.isfile(path):
            os.makedirs(settings.DATA, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write('{\n "_help": "Change a key: put the US key letter and 4 values [normal, shift, AltGr, AltGr+shift]. Save, then change any setting (or restart July 36).",\n "_example": {"f": ["\u09be", "\u0985", "", ""]}\n}\n')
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
    def download_pack(s, sig):
        def run():
            try:
                def cb(done, total, name): sig.emit(int(done * 100 / max(1, total)) if done < total else 99, "")
                download_offline_pack(cb); sig.emit(100, "")
            except Exception as e: log(traceback.format_exc()); sig.emit(-1, why(e))
        threading.Thread(target=run, daemon=True).start()

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QTextEdit, QPushButton, QLabel, QApplication
from .theme import app_icon
from .settings_win import CSS
from .. import history, BRAND
from ..i18n import t

KIND = lambda k: {"voice": t("Voice"), "voice+translate": t("Voice → translated"), "selection+translate": t("Selection → translated")}.get(k, k)

class HistoryWindow(QWidget):
    def __init__(s):
        super().__init__(); s.setWindowTitle(f"{BRAND} — {t('History')}"); s.setWindowIcon(app_icon()[0]); s.setStyleSheet(CSS); s.resize(640, 560); s.items = []
        v = QVBoxLayout(s); v.addWidget(QLabel(t("Everything you dictated or translated (stored only on this PC). Click an entry to see it; copy it with the buttons.")))
        s.lst = QListWidget(); s.lst.currentRowChanged.connect(s._show); v.addWidget(s.lst, 3)
        s.det = QTextEdit(); s.det.setReadOnly(True); v.addWidget(s.det, 2)
        r = QHBoxLayout(); b1, b2, b3, b4 = QPushButton(t("Copy result")), QPushButton(t("Copy original")), QPushButton(t("Refresh")), QPushButton(t("Clear all"))
        b1.clicked.connect(lambda: s._copy("text")); b2.clicked.connect(lambda: s._copy("orig")); b3.clicked.connect(s.refresh); b4.clicked.connect(s._clear)
        for b in (b1, b2, b3, b4): r.addWidget(b)
        v.addLayout(r); s.refresh()
    def refresh(s):
        s.items = list(reversed(history.load())); s.lst.clear()
        for e in s.items:
            t = e["text"].replace("\n", " "); s.lst.addItem(f"{e['t'][5:16]}   {t[:70]}{'…' if len(t) > 70 else ''}")
        if s.items: s.lst.setCurrentRow(0)
        else: s.det.setPlainText(t("Nothing yet. Dictate or translate something and it will appear here."))
    def _show(s, i):
        if 0 <= i < len(s.items):
            e = s.items[i]; s.det.setPlainText(f"{e['t']}   ·   {KIND(e['kind'])}\n\n{e['text']}" + (f"\n\n— {t('original')} ({e.get('src', '')}) —\n{e['orig']}" if e.get("orig") else ""))
    def _copy(s, k):
        i = s.lst.currentRow()
        if 0 <= i < len(s.items) and s.items[i].get(k): QApplication.clipboard().setText(s.items[i][k])
    def _clear(s): history.clear(); s.refresh()
    def showEvent(s, e): s.refresh(); super().showEvent(e)

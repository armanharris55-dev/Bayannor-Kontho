"""Shared Qt style sheet pieces (modern, flat, rounded). Check marks / arrows are PNGs rendered from the line icons."""
from . import icons
from .theme import ACCENT_HEX, ACCENT_D_HEX, ACCENT_L_HEX, INK_HEX, MUTED_HEX, LINE_HEX, RED_HEX

def controls(fs=13):
    """Buttons, inputs, checkboxes, sliders, lists, scroll bars. fs = base font size in px."""
    ck, dn = icons.url(icons.png("check", "#ffffff", 14, 3)), icons.url(icons.png("chevron-down", MUTED_HEX, 14, 2.4))
    return f"""
QWidget{{font-family:'Segoe UI Variable Text','Segoe UI','Nirmala UI','Noto Sans',sans-serif;font-size:{fs}px;color:{INK_HEX}}}
QLabel{{background:transparent}}
QPushButton{{background:#ffffff;border:1px solid #cfdad2;border-radius:9px;padding:8px 16px}}
QPushButton:hover{{background:#f0f6f1;border-color:#aebfb2}}
QPushButton:pressed{{background:#e1ece3}}
QPushButton:disabled{{color:#9aa89e;background:#f3f6f4;border-color:#e0e7e1}}
QPushButton#primary{{background:{ACCENT_HEX};color:#fff;border:1px solid {ACCENT_D_HEX};font-weight:600}}
QPushButton#primary:hover{{background:{ACCENT_D_HEX}}}
QPushButton#danger{{background:{RED_HEX};color:#fff;border:1px solid #a8101d;font-weight:600}}
QPushButton#danger:hover{{background:#b61a28}}
QPushButton#link{{background:transparent;border:none;color:{ACCENT_HEX};padding:4px 6px;font-weight:600}}
QPushButton#link:hover{{background:{ACCENT_L_HEX};border-radius:6px}}
QComboBox{{background:#fff;border:1px solid #cfdad2;border-radius:9px;padding:7px 12px;min-height:22px;combobox-popup:0}}
QComboBox:hover{{border-color:#9fb3a4;background:#fafcfa}}
QComboBox:focus,QComboBox:on{{border-color:{ACCENT_HEX}}}
QComboBox::drop-down{{border:none;width:26px}}
QComboBox::down-arrow{{image:url({dn});width:14px;height:14px}}
QComboBox QAbstractItemView{{background:#fff;border:1px solid #cfdad2;border-radius:8px;selection-background-color:{ACCENT_L_HEX};selection-color:{ACCENT_D_HEX};outline:0;padding:4px}}
QComboBox QAbstractItemView::item{{min-height:28px;padding:2px 8px;border-radius:6px}}
QSpinBox{{background:#fff;border:1px solid #c7d3c9;border-radius:7px;padding:5px 8px;min-width:70px}}
QCheckBox{{spacing:10px;background:transparent}}
QCheckBox::indicator{{width:18px;height:18px;border:1.5px solid #8fa395;border-radius:5px;background:#fff}}
QCheckBox::indicator:hover{{border-color:{ACCENT_HEX}}}
QCheckBox::indicator:checked{{background:{ACCENT_HEX};border-color:{ACCENT_HEX};image:url({ck})}}
QProgressBar{{border:none;background:#e3ebe5;border-radius:4px;max-height:8px;min-height:8px;text-align:center;color:transparent}}
QProgressBar::chunk{{background:{ACCENT_HEX};border-radius:4px}}
QSlider::groove:horizontal{{height:6px;background:#dbe5dd;border-radius:3px}}
QSlider::sub-page:horizontal{{background:{ACCENT_HEX};border-radius:3px}}
QSlider::handle:horizontal{{background:#fff;border:2px solid {ACCENT_HEX};width:14px;height:14px;margin:-6px 0;border-radius:9px}}
QLineEdit{{background:#fff;border:1px solid #cfdad2;border-radius:9px;padding:8px 12px;selection-background-color:{ACCENT_L_HEX}}}
QLineEdit:focus{{border-color:{ACCENT_HEX}}}
QTextEdit{{background:#fff;border:1px solid #c7d3c9;border-radius:8px;padding:6px}}
QListWidget{{background:#fff;border:1px solid {LINE_HEX};border-radius:9px;outline:0;padding:3px}}
QListWidget::item{{padding:6px 9px;border-radius:6px}}
QListWidget::item:hover{{background:#eef4ef}}
QListWidget::item:selected{{background:{ACCENT_L_HEX};color:{ACCENT_D_HEX};font-weight:600}}
QScrollArea{{border:none;background:transparent}}
QScrollBar:vertical{{width:10px;background:transparent;margin:2px}}
QScrollBar::handle:vertical{{background:#c3d0c6;border-radius:4px;min-height:30px}}
QScrollBar::handle:vertical:hover{{background:#a7b9ac}}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0}}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{{background:transparent}}
QMenu{{background:#fff;border:1px solid {LINE_HEX};border-radius:10px;padding:6px}}
QMenu::item{{padding:8px 26px 8px 12px;border-radius:6px;margin:1px 2px}}
QMenu::item:selected{{background:{ACCENT_L_HEX};color:{ACCENT_D_HEX}}}
QMenu::separator{{height:1px;background:{LINE_HEX};margin:5px 8px}}
QToolTip{{background:#fff;color:{INK_HEX};border:1px solid {LINE_HEX};padding:4px 8px}}
"""

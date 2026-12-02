# SPDX-License-Identifier: GPL-3.0-or-later
"""
Sila Linux — Native Desktop UI Theme & Grouped List Primitives
Inspired by KDE Plasma 6 Breeze, GNOME Settings, and Linux Mint utilities:
- Neutral Light (default) & Dark palettes — no dark-dashboard clichés
- Grouped settings lists with crisp 1px hairline separators
- Native spacing, restrained typography, subtle accent (#2A6F73)
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from apps.sila_common.icons import render_icon


PALETTES = {
    "light": {
        "window_bg": "#F5F6F8",
        "sidebar_bg": "#ECEEF2",
        "surface": "#FFFFFF",
        "surface_hover": "#F8F9FB",
        "border": "#DCDFE6",
        "divider": "#E8EAEF",
        "text": "#1D2129",
        "text_secondary": "#5C6470",
        "text_muted": "#7A828E",
        "nav_active_bg": "#DDE2EA",
        "nav_hover_bg": "#E4E7ED",
        "accent": "#266D73",
        "accent_hover": "#1E5B60",
        "accent_text": "#FFFFFF",
        "btn_bg": "#FFFFFF",
        "btn_hover": "#F2F4F7",
        "btn_border": "#CDD2DC",
        "ok_text": "#1E7A4C",
        "warn_text": "#9A5B13",
        "statusbar_bg": "#ECEEF2",
        "log_bg": "#F9FAFB",
        "icon": "#3C4450",
        "icon_muted": "#6E7785",
    },
    "dark": {
        "window_bg": "#1E2024",
        "sidebar_bg": "#181A1D",
        "surface": "#26292E",
        "surface_hover": "#2C3036",
        "border": "#363A42",
        "divider": "#30343B",
        "text": "#E6E8EC",
        "text_secondary": "#A5ACB8",
        "text_muted": "#828A96",
        "nav_active_bg": "#31363F",
        "nav_hover_bg": "#25282E",
        "accent": "#2E8187",
        "accent_hover": "#37939A",
        "accent_text": "#FFFFFF",
        "btn_bg": "#2E3238",
        "btn_hover": "#373C44",
        "btn_border": "#424852",
        "ok_text": "#5AC48F",
        "warn_text": "#E5A852",
        "statusbar_bg": "#181A1D",
        "log_bg": "#16181B",
        "icon": "#C5CBD6",
        "icon_muted": "#8C94A2",
    },
}


def build_stylesheet(mode: str = "light") -> str:
    c = PALETTES["dark" if mode == "dark" else "light"]
    return f"""
    QMainWindow, QWidget#RootWindow, QWidget#ScrollContent {{
        background-color: {c['window_bg']};
        color: {c['text']};
        font-family: "Noto Sans", "Segoe UI", system-ui, sans-serif;
        font-size: 13px;
    }}

    QLabel {{
        color: {c['text']};
        background-color: transparent;
    }}

    QFrame#Sidebar {{
        background-color: {c['sidebar_bg']};
        border-right: 1px solid {c['border']};
    }}

    QFrame#HeaderBar {{
        background-color: {c['sidebar_bg']};
        border-bottom: 1px solid {c['border']};
    }}

    QFrame#StatusBar {{
        background-color: {c['statusbar_bg']};
        border-top: 1px solid {c['border']};
    }}

    QPushButton#NavItem {{
        text-align: left;
        padding: 8px 10px;
        border: none;
        border-radius: 5px;
        background-color: transparent;
        color: {c['text_secondary']};
        font-size: 13px;
        font-weight: 500;
    }}
    QPushButton#NavItem:hover {{
        background-color: {c['nav_hover_bg']};
        color: {c['text']};
    }}
    QPushButton#NavItem[active="true"] {{
        background-color: {c['nav_active_bg']};
        color: {c['text']};
        font-weight: 600;
    }}

    QWidget#RowContainer {{
        background-color: transparent;
    }}

    QFrame#GroupBox {{
        background-color: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 6px;
    }}

    QFrame#GroupDivider {{
        background-color: {c['divider']};
        max-height: 1px;
        min-height: 1px;
        border: none;
    }}

    QPushButton#TileButton {{
        background-color: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        text-align: left;
        padding: 12px 14px;
    }}
    QPushButton#TileButton:hover {{
        background-color: {c['surface_hover']};
        border-color: {c['btn_border']};
    }}

    QLabel#PageTitle {{
        font-size: 18px;
        font-weight: 600;
        color: {c['text']};
    }}

    QLabel#PageSubtitle {{
        font-size: 12.5px;
        color: {c['text_secondary']};
    }}

    QLabel#GroupHeader {{
        font-size: 12px;
        font-weight: 600;
        color: {c['text_secondary']};
    }}

    QLabel#RowTitle {{
        font-size: 13px;
        font-weight: 600;
        color: {c['text']};
    }}

    QLabel#RowSubtitle {{
        font-size: 12px;
        color: {c['text_secondary']};
    }}

    QLabel#StatusOk {{
        font-size: 12px;
        font-weight: 600;
        color: {c['ok_text']};
    }}

    QLabel#StatusWarn {{
        font-size: 12px;
        font-weight: 600;
        color: {c['warn_text']};
    }}

    QLabel#StatusBarText {{
        font-size: 12px;
        color: {c['text_secondary']};
    }}

    QPushButton#PrimaryButton {{
        background-color: {c['accent']};
        color: {c['accent_text']};
        border: 1px solid {c['accent']};
        border-radius: 5px;
        padding: 5px 13px;
        font-size: 12.5px;
        font-weight: 600;
    }}
    QPushButton#PrimaryButton:hover {{
        background-color: {c['accent_hover']};
        border-color: {c['accent_hover']};
    }}
    QPushButton#PrimaryButton:disabled {{
        background-color: {c['nav_active_bg']};
        border-color: {c['border']};
        color: {c['text_muted']};
    }}

    QPushButton#SecondaryButton {{
        background-color: {c['btn_bg']};
        color: {c['text']};
        border: 1px solid {c['btn_border']};
        border-radius: 5px;
        padding: 5px 12px;
        font-size: 12.5px;
        font-weight: 500;
    }}
    QPushButton#SecondaryButton:hover {{
        background-color: {c['btn_hover']};
    }}

    QToolButton#FlatToolButton {{
        background-color: transparent;
        color: {c['text_secondary']};
        border: 1px solid transparent;
        border-radius: 4px;
        padding: 4px 7px;
        font-size: 12px;
    }}
    QToolButton#FlatToolButton:hover {{
        background-color: {c['nav_hover_bg']};
        color: {c['text']};
    }}

    QToolButton#InfoToolButton {{
        background-color: transparent;
        border: none;
        padding: 2px;
        border-radius: 4px;
    }}
    QToolButton#InfoToolButton:hover {{
        background-color: {c['nav_hover_bg']};
    }}

    QScrollArea {{
        border: none;
        background-color: {c['window_bg']};
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px 0;
    }}
    QScrollBar::handle:vertical {{
        background: {c['btn_border']};
        border-radius: 4px;
        min-height: 28px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {c['text_muted']};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QPlainTextEdit#LogDrawer {{
        background-color: {c['log_bg']};
        color: {c['text_secondary']};
        border: none;
        border-top: 1px solid {c['border']};
        font-family: "Noto Sans Mono", "Consolas", monospace;
        font-size: 11.5px;
        padding: 8px 14px;
    }}

    QCheckBox {{
        color: {c['text_secondary']};
        font-size: 12px;
        spacing: 7px;
    }}

    QRadioButton {{
        color: {c['text']};
        font-size: 13px;
        spacing: 8px;
        background-color: transparent;
    }}
    QRadioButton::indicator {{
        width: 14px;
        height: 14px;
        border-radius: 8px;
        border: 1.5px solid {c['btn_border']};
        background-color: {c['surface']};
    }}
    QRadioButton::indicator:hover {{
        border-color: {c['accent']};
    }}
    QRadioButton::indicator:checked {{
        width: 6px;
        height: 6px;
        border-radius: 8px;
        border: 5px solid {c['accent']};
        background-color: #FFFFFF;
    }}
    """


class SilaLogoWidget(QWidget):
    """Crisp vector-painted Sila monolith mark adapting cleanly to light/dark themes."""

    def __init__(self, size: int = 24, mode: str = "light", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.mode = mode
        self.setFixedSize(size, size)

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale = self.width() / 256.0
        p.scale(scale, scale)
        p.setPen(Qt.PenStyle.NoPen)

        upper = QPolygonF([
            QPointF(72, 32), QPointF(208, 32), QPointF(208, 80), QPointF(120, 80),
            QPointF(104, 96), QPointF(184, 96), QPointF(184, 144), QPointF(48, 144),
            QPointF(48, 56),
        ])
        lower = QPolygonF([
            QPointF(72, 112), QPointF(208, 112), QPointF(208, 200), QPointF(184, 224),
            QPointF(48, 224), QPointF(48, 176), QPointF(136, 176), QPointF(152, 160),
            QPointF(72, 160),
        ])
        keystone = QPolygonF([
            QPointF(104, 96), QPointF(184, 96), QPointF(152, 160), QPointF(72, 160),
        ])

        if self.mode == "dark":
            c_top, c_bot, c_mid = "#E5E9F0", "#9AA5B4", "#3EA3A3"
        else:
            c_top, c_bot, c_mid = "#333C47", "#1E242B", "#266D73"

        p.setBrush(QColor(c_top))
        p.drawPolygon(upper)
        p.setBrush(QColor(c_bot))
        p.drawPolygon(lower)
        p.setBrush(QColor(c_mid))
        p.drawPolygon(keystone)


def make_info_tool(title: str, explanation: str, mode: str = "light", parent: QWidget | None = None) -> QToolButton:
    btn = QToolButton(parent)
    btn.setObjectName("InfoToolButton")
    btn.setIcon(render_icon("info", PALETTES[mode]["icon_muted"], 15))
    btn.setToolTip(explanation)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.clicked.connect(lambda: QMessageBox.information(parent, title, explanation))
    return btn


class GroupedListBox(QFrame):
    """Native desktop settings group box (single container with 1px horizontal row dividers)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("GroupBox")
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)
        self._row_count = 0

    def add_row(self, widget: QWidget) -> None:
        if self._row_count > 0:
            div = QFrame()
            div.setObjectName("GroupDivider")
            self._layout.addWidget(div)
        self._layout.addWidget(widget)
        self._row_count += 1


def make_setting_row(
    title: str,
    subtitle: str,
    action_widget: QWidget | None = None,
    info_text: str | None = None,
    mode: str = "light",
    parent: QWidget | None = None,
) -> QWidget:
    row_widget = QWidget(parent)
    row_widget.setObjectName("RowContainer")
    layout = QHBoxLayout(row_widget)
    layout.setContentsMargins(14, 11, 14, 11)
    layout.setSpacing(12)

    left = QVBoxLayout()
    left.setSpacing(2)

    title_line = QHBoxLayout()
    title_line.setSpacing(5)
    t_lbl = QLabel(title)
    t_lbl.setObjectName("RowTitle")
    title_line.addWidget(t_lbl)
    if info_text:
        title_line.addWidget(make_info_tool(title, info_text, mode=mode, parent=parent))
    title_line.addStretch()

    s_lbl = QLabel(subtitle)
    s_lbl.setObjectName("RowSubtitle")
    s_lbl.setWordWrap(True)

    left.addLayout(title_line)
    left.addWidget(s_lbl)
    layout.addLayout(left, stretch=1)

    if action_widget is not None:
        layout.addWidget(action_widget, alignment=Qt.AlignmentFlag.AlignVCenter)

    return row_widget


def make_group_section(header_text: str, group_box: GroupedListBox) -> QWidget:
    wrapper = QWidget()
    wrapper.setObjectName("RowContainer")
    layout = QVBoxLayout(wrapper)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    lbl = QLabel(header_text)
    lbl.setObjectName("GroupHeader")
    layout.addWidget(lbl)
    layout.addWidget(group_box)
    return wrapper


def make_quick_tile(
    icon_name: str,
    title: str,
    subtitle: str,
    mode: str,
    on_click,
    parent: QWidget | None = None,
) -> QPushButton:
    btn = QPushButton(parent)
    btn.setObjectName("TileButton")
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    btn.setMinimumHeight(68)
    btn.clicked.connect(on_click)

    layout = QHBoxLayout(btn)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(11)

    icon_lbl = QLabel()
    icon_lbl.setPixmap(render_icon(icon_name, PALETTES[mode]["accent"], 20).pixmap(20, 20))
    icon_lbl.setStyleSheet("background-color: transparent;")
    layout.addWidget(icon_lbl, alignment=Qt.AlignmentFlag.AlignTop)

    text_col = QVBoxLayout()
    text_col.setSpacing(2)
    t = QLabel(title)
    t.setObjectName("RowTitle")
    t.setStyleSheet("background-color: transparent;")
    s = QLabel(subtitle)
    s.setObjectName("RowSubtitle")
    s.setWordWrap(True)
    s.setStyleSheet("background-color: transparent;")
    text_col.addWidget(t)
    text_col.addWidget(s)
    layout.addLayout(text_col, stretch=1)

    arrow = QLabel()
    arrow.setPixmap(render_icon("chevron_right", PALETTES[mode]["icon_muted"], 14).pixmap(14, 14))
    arrow.setStyleSheet("background-color: transparent;")
    layout.addWidget(arrow, alignment=Qt.AlignmentFlag.AlignVCenter)

    return btn

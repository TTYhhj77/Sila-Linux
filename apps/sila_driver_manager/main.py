# SPDX-License-Identifier: GPL-3.0-or-later
"""
Sila Driver Manager — Native Desktop Hardware & Driver Utility
Designed after Linux Mint Driver Manager / KDE System Settings:
- Grouped hardware sections with monochrome vector icons
- Real radio-button driver choices per device + bottom Apply Changes bar
- Collapsible command details drawer (hidden by default)
- Light (default) & Dark native neutral themes + EN/TH toggle
"""

from __future__ import annotations

import argparse
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from apps.sila_common.icons import render_icon
from apps.sila_common.system import (
    HardwareDriverItem,
    SilaSystemBackend,
    build_apt_install_command,
)
from apps.sila_common.theme import (
    PALETTES,
    GroupedListBox,
    SilaLogoWidget,
    build_stylesheet,
    make_info_tool,
)


class DriverManagerWindow(QMainWindow):
    def __init__(
        self,
        backend: SilaSystemBackend | None = None,
        lang: str = "en",
        theme_mode: str = "light",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.backend = backend or SilaSystemBackend()
        self.lang = lang if lang in ("en", "th") else "en"
        self.theme_mode = theme_mode if theme_mode in ("light", "dark") else "light"
        self._pending_packages: dict[str, str | None] = {}
        self._log_visible = False
        self._log_lines: list[str] = []

        self.resize(780, 560)
        self.setMinimumSize(660, 460)
        self._apply_theme_and_build()

    def _tr(self, en: str, th: str) -> str:
        return th if self.lang == "th" else en

    def _apply_theme_and_build(self) -> None:
        self.setStyleSheet(build_stylesheet(self.theme_mode))
        self.setWindowTitle(self._tr("Sila Driver Manager", "ตัวจัดการไดรเวอร์ Sila Linux"))
        c = PALETTES[self.theme_mode]

        root = QWidget()
        root.setObjectName("RootWindow")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Clean header toolbar
        header = QFrame()
        header.setObjectName("HeaderBar")
        hdr_layout = QHBoxLayout(header)
        hdr_layout.setContentsMargins(16, 10, 14, 10)
        hdr_layout.setSpacing(10)

        hdr_layout.addWidget(SilaLogoWidget(22, mode=self.theme_mode))
        title = QLabel(self._tr("Driver Manager", "จัดการไดรเวอร์"))
        title.setObjectName("RowTitle")
        title.setStyleSheet("font-size: 14px;")
        hdr_layout.addWidget(title)
        hdr_layout.addStretch()

        rescan_btn = QToolButton()
        rescan_btn.setObjectName("FlatToolButton")
        rescan_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        rescan_btn.setIcon(render_icon("refresh", c["icon"], 15))
        rescan_btn.setText(self._tr("Rescan", "สแกนใหม่"))
        rescan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        rescan_btn.clicked.connect(self._rescan)
        hdr_layout.addWidget(rescan_btn)

        lang_btn = QToolButton()
        lang_btn.setObjectName("FlatToolButton")
        lang_btn.setText("ไทย" if self.lang == "en" else "EN")
        lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lang_btn.clicked.connect(self._toggle_language)
        hdr_layout.addWidget(lang_btn)

        theme_btn = QToolButton()
        theme_btn.setObjectName("FlatToolButton")
        theme_btn.setIcon(render_icon("moon" if self.theme_mode == "light" else "sun", c["icon"], 15))
        theme_btn.setToolTip(self._tr("Switch Light / Dark theme", "สลับธีมสว่าง / มืด"))
        theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        theme_btn.clicked.connect(self._toggle_theme)
        hdr_layout.addWidget(theme_btn)

        outer.addWidget(header)

        # Scrollable hardware sections
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("ScrollContent")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 16, 20, 16)
        content_layout.setSpacing(14)

        intro = QLabel(
            self._tr(
                "Select drivers for detected hardware. Official Debian packages are used to keep your system stable.",
                "เลือกไดรเวอร์สำหรับอุปกรณ์ที่ตรวจพบ ระบบใช้แพ็กเกจอย่างเป็นทางการจาก Debian เพื่อความเสถียร",
            )
        )
        intro.setObjectName("PageSubtitle")
        intro.setWordWrap(True)
        content_layout.addWidget(intro)

        self._pending_packages.clear()
        devices = self.backend.scan_hardware()
        for dev in devices:
            content_layout.addWidget(self._build_device_section(dev))

        content_layout.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll, stretch=1)

        # Optional collapsible log drawer (hidden by default)
        self.log_drawer = QPlainTextEdit()
        self.log_drawer.setObjectName("LogDrawer")
        self.log_drawer.setReadOnly(True)
        self.log_drawer.setFixedHeight(92)
        self.log_drawer.setPlainText("\n".join(self._log_lines))
        self.log_drawer.setVisible(self._log_visible)
        outer.addWidget(self.log_drawer)

        # Clean native bottom footer bar
        footer = QFrame()
        footer.setObjectName("StatusBar")
        f_layout = QHBoxLayout(footer)
        f_layout.setContentsMargins(16, 8, 16, 8)
        f_layout.setSpacing(10)

        self.status_lbl = QLabel()
        self.status_lbl.setObjectName("StatusBarText")
        f_layout.addWidget(self.status_lbl, stretch=1)

        self.details_btn = QToolButton()
        self.details_btn.setObjectName("FlatToolButton")
        self.details_btn.setText(self._tr("Details", "รายละเอียด"))
        self.details_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.details_btn.clicked.connect(self._toggle_log)
        f_layout.addWidget(self.details_btn)

        self.apply_btn = QPushButton(self._tr("Apply Changes", "ติดตั้งที่เลือก"))
        self.apply_btn.setObjectName("PrimaryButton")
        self.apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apply_btn.clicked.connect(self._apply_changes)
        f_layout.addWidget(self.apply_btn)

        outer.addWidget(footer)
        self.setCentralWidget(root)
        self._update_footer_state()

    def _build_device_section(self, item: HardwareDriverItem) -> QWidget:
        c = PALETTES[self.theme_mode]
        box = GroupedListBox(self)

        # Header row inside the group box (icon + device name + info icon)
        hdr = QWidget()
        hdr.setObjectName("RowContainer")
        h_layout = QHBoxLayout(hdr)
        h_layout.setContentsMargins(14, 11, 14, 10)
        h_layout.setSpacing(10)

        icon_name = "wifi" if item.category == "Wireless" else "chip"
        ico = QLabel()
        ico.setPixmap(render_icon(icon_name, c["icon"], 18).pixmap(18, 18))
        h_layout.addWidget(ico)

        name_col = QVBoxLayout()
        name_col.setSpacing(1)
        dev_lbl = QLabel(item.device_name)
        dev_lbl.setObjectName("RowTitle")
        cat_lbl = QLabel(f"{item.vendor} • {item.category}")
        cat_lbl.setObjectName("RowSubtitle")
        name_col.addWidget(dev_lbl)
        name_col.addWidget(cat_lbl)
        h_layout.addLayout(name_col, stretch=1)

        summary = item.summary_th if self.lang == "th" else item.summary_en
        h_layout.addWidget(make_info_tool(item.device_name, summary, mode=self.theme_mode, parent=self))
        box.add_row(hdr)

        # Driver choices row(s)
        choices = QWidget()
        choices.setObjectName("RowContainer")
        ch_layout = QVBoxLayout(choices)
        ch_layout.setContentsMargins(42, 10, 14, 12)
        ch_layout.setSpacing(7)

        if item.recommended_pkg and item.status == "Action Recommended":
            group = QButtonGroup(self)

            rb_prop = QRadioButton(
                self._tr(
                    f"{item.vendor} official driver ({item.recommended_pkg}) — Recommended",
                    f"ไดรเวอร์ทางการของ {item.vendor} ({item.recommended_pkg}) — แนะนำ",
                )
            )
            rb_curr = QRadioButton(
                self._tr(
                    f"Continue using {item.current_driver} (active)",
                    f"ใช้ {item.current_driver} ต่อไป (ใช้อยู่ปัจจุบัน)",
                )
            )
            rb_curr.setChecked(True)
            group.addButton(rb_prop)
            group.addButton(rb_curr)

            dev_key = item.device_name
            pkg = item.recommended_pkg
            rb_prop.toggled.connect(lambda checked, k=dev_key, p=pkg: self._on_driver_choice(k, p if checked else None))

            desc = QLabel(summary)
            desc.setObjectName("RowSubtitle")
            desc.setWordWrap(True)
            desc.setContentsMargins(22, 0, 0, 2)

            ch_layout.addWidget(rb_prop)
            ch_layout.addWidget(desc)
            ch_layout.addWidget(rb_curr)
        else:
            ready_row = QHBoxLayout()
            ready_row.setSpacing(6)
            chk = QLabel()
            chk.setPixmap(render_icon("check", c["ok_text"], 15).pixmap(15, 15))
            ok_lbl = QLabel(
                self._tr(
                    f"Working with {item.current_driver}",
                    f"พร้อมใช้งานด้วย {item.current_driver}",
                )
            )
            ok_lbl.setObjectName("StatusOk")
            ready_row.addWidget(chk)
            ready_row.addWidget(ok_lbl)
            ready_row.addStretch()
            ch_layout.addLayout(ready_row)

            desc = QLabel(summary)
            desc.setObjectName("RowSubtitle")
            desc.setWordWrap(True)
            ch_layout.addWidget(desc)

        box.add_row(choices)
        return box

    def _on_driver_choice(self, device_key: str, pkg: str | None) -> None:
        if pkg is None:
            self._pending_packages.pop(device_key, None)
        else:
            self._pending_packages[device_key] = pkg
        self._update_footer_state()

    def _update_footer_state(self) -> None:
        pkgs = [p for p in self._pending_packages.values() if p]
        self.apply_btn.setEnabled(bool(pkgs))
        mode_tag = self._tr("Preview mode", "โหมดพรีวิว") if self.backend.demo_mode else self._tr("Ready", "พร้อมใช้งาน")
        if pkgs:
            self.status_lbl.setText(
                self._tr(
                    f"{len(pkgs)} driver change selected ({', '.join(pkgs)}) • {mode_tag}",
                    f"เลือกติดตั้ง {len(pkgs)} รายการ ({', '.join(pkgs)}) • {mode_tag}",
                )
            )
        else:
            self.status_lbl.setText(
                self._tr(f"No pending changes • {mode_tag}", f"ไม่มีการเปลี่ยนแปลงที่รอติดตั้ง • {mode_tag}")
            )

    def _apply_changes(self) -> None:
        pkgs = [p for p in self._pending_packages.values() if p]
        if not pkgs:
            return
        cmd = build_apt_install_command(pkgs, use_pkexec=True)
        res = self.backend.run_command(cmd, on_log=self._append_log)
        if not self._log_visible:
            self._toggle_log()
        if res.returncode == 0:
            self.status_lbl.setText(
                self._tr("Simulated installation complete.", "จำลองการติดตั้งเรียบร้อย")
                if res.simulated
                else self._tr("Installed successfully. Reboot to activate.", "ติดตั้งสำเร็จ กรุณารีสตาร์ทเครื่อง")
            )

    def _append_log(self, line: str) -> None:
        self._log_lines.append(line)
        self.log_drawer.appendPlainText(line)

    def _toggle_log(self) -> None:
        self._log_visible = not self._log_visible
        self.log_drawer.setVisible(self._log_visible)

    def _rescan(self) -> None:
        self._append_log("Rescanned PCI hardware devices.")
        self._apply_theme_and_build()

    def _toggle_language(self) -> None:
        self.lang = "th" if self.lang == "en" else "en"
        self._apply_theme_and_build()

    def _toggle_theme(self) -> None:
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        self._apply_theme_and_build()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sila Driver Manager")
    parser.add_argument("--demo", action="store_true", help="Run in safe preview mode")
    parser.add_argument("--lang", choices=["en", "th"], default="en")
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    args = parser.parse_args(argv)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    backend = SilaSystemBackend(demo_mode=True if args.demo else None)
    win = DriverManagerWindow(backend=backend, lang=args.lang, theme_mode=args.theme)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

# SPDX-License-Identifier: GPL-3.0-or-later
"""
Sila Welcome Hub — Native Desktop Setup & Control Utility
Modeled after KDE Plasma Welcome Center & GNOME Settings:
- Clean neutral Light (default) & Dark themes
- Compact icon sidebar, grouped 1px-divided settings lists, 2-column quick start
- Quiet bottom status bar with collapsible Details drawer (no empty log clutter)
"""

from __future__ import annotations

import argparse
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from apps.sila_common.icons import render_icon
from apps.sila_common.system import (
    INPUT_SHORTCUTS,
    SilaSystemBackend,
    build_apt_install_command,
    build_flatpak_install_command,
)
from apps.sila_common.theme import (
    PALETTES,
    GroupedListBox,
    SilaLogoWidget,
    build_stylesheet,
    make_group_section,
    make_quick_tile,
    make_setting_row,
)
from apps.sila_driver_manager.main import DriverManagerWindow


NAV_ITEMS = [
    ("overview", "home", "Start", "เริ่มต้น"),
    ("browsers", "globe", "Browsers", "เบราว์เซอร์"),
    ("terminals", "terminal", "Terminals", "เทอร์มินัล"),
    ("packs", "box", "Software", "ชุดโปรแกรม"),
    ("system", "sliders", "Kernel && Input", "เคอร์เนลและภาษา"),
]

BROWSER_OPTIONS = [
    (
        "Firefox ESR",
        "Preinstalled reliable baseline browser (Debian).",
        "ติดตั้งมาเป็นค่าเริ่มต้นเพื่อความเสถียรและปลอดภัย",
        "Always kept installed as a reliable baseline browser.",
        "installed",
        [],
    ),
    (
        "Brave",
        "Chromium-based browser with built-in ad and tracker blocking.",
        "เบราว์เซอร์สาย Chromium พร้อมตัวกันโฆษณาในตัว",
        "Installed via Flathub without altering core Debian libraries.",
        "flatpak",
        ["com.brave.Browser"],
    ),
    (
        "Chromium",
        "Open-source browser directly from the Debian repository.",
        "เบราว์เซอร์โอเพนซอร์สจากคลัง Debian โดยตรง",
        "Official Debian package.",
        "apt",
        ["chromium"],
    ),
    (
        "Vivaldi",
        "Customizable workspace browser with tab tiling.",
        "เบราว์เซอร์สำหรับสายทำงาน จัดการแท็บได้ละเอียด",
        "Installed via Flathub for automatic sandboxed updates.",
        "flatpak",
        ["com.vivaldi.Vivaldi"],
    ),
]

TERMINAL_OPTIONS = [
    (
        "Konsole",
        "Default KDE terminal configured with Fish shell and fastfetch.",
        "เทอร์มินัลหลักของ KDE พร้อม Fish shell และโลโก้ Sila",
        "Runs /usr/bin/fish interactively while keeping /bin/bash as the safe login shell.",
        "installed",
        [],
    ),
    (
        "Kitty",
        "GPU-accelerated terminal emulator with splits and tabs.",
        "เทอร์มินัลเร่งความเร็วด้วยการ์ดจอ แบ่งหน้าต่างได้ลื่นไหล",
        "Official Debian package; works directly with your Fish configuration.",
        "apt",
        ["kitty"],
    ),
    (
        "Alacritty",
        "Minimal, fast GPU-accelerated terminal written in Rust.",
        "เทอร์มินัลขนาดเบาและเร็วมาก เน้นความเรียบง่าย",
        "Official Debian package.",
        "apt",
        ["alacritty"],
    ),
]

ROLE_PACKS = [
    (
        "Gaming Pack",
        "Steam and Lutris (Flathub) with GameMode & Vulkan support.",
        "ชุดสำหรับสายเกม: Steam และ Lutris พร้อมรองรับ Vulkan / GameMode",
        "Installs Steam and Lutris cleanly via Flathub.",
        "flatpak",
        ["com.valvesoftware.Steam", "net.lutris.Lutris"],
    ),
    (
        "Office & Work",
        "ONLYOFFICE Desktop Editors for DOCX, XLSX, and PPTX files.",
        "ชุดทำงานเอกสาร: ONLYOFFICE รองรับไฟล์ Microsoft Office ได้ดี",
        "Installed via Flathub so office apps stay modern on Debian Stable.",
        "flatpak",
        ["org.onlyoffice.desktopeditors"],
    ),
    (
        "Media & Creation",
        "OBS Studio for screen recording/streaming and Krita for illustration.",
        "ชุดสายสร้างสรรค์: OBS Studio และ Krita",
        "Both apps run natively with Wayland screen capture support.",
        "flatpak",
        ["com.obsproject.Studio", "org.kde.krita"],
    ),
]


class WelcomeHubWindow(QMainWindow):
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
        self.driver_window: DriverManagerWindow | None = None
        self.nav_buttons: list[QPushButton] = []
        self._current_page = 0
        self._autostart_checked = True
        self._log_visible = False
        self._log_lines: list[str] = []

        self.resize(900, 600)
        self.setMinimumSize(780, 500)
        self._apply_theme_and_build()

    def _tr(self, en: str, th: str) -> str:
        return th if self.lang == "th" else en

    def _apply_theme_and_build(self) -> None:
        self.setStyleSheet(build_stylesheet(self.theme_mode))
        self.setWindowTitle(self._tr("Sila Welcome", "ศูนย์เริ่มต้น Sila Linux"))
        c = PALETTES[self.theme_mode]

        root = QWidget()
        root.setObjectName("RootWindow")
        root_v = QVBoxLayout(root)
        root_v.setContentsMargins(0, 0, 0, 0)
        root_v.setSpacing(0)

        # Middle split (sidebar + content)
        body_row = QHBoxLayout()
        body_row.setContentsMargins(0, 0, 0, 0)
        body_row.setSpacing(0)

        # Compact neutral left sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(204)
        side_l = QVBoxLayout(sidebar)
        side_l.setContentsMargins(10, 14, 10, 12)
        side_l.setSpacing(3)

        brand = QHBoxLayout()
        brand.setContentsMargins(6, 0, 4, 8)
        brand.setSpacing(9)
        brand.addWidget(SilaLogoWidget(22, mode=self.theme_mode))
        b_lbl = QLabel("Sila Linux")
        b_lbl.setObjectName("RowTitle")
        b_lbl.setStyleSheet("font-size: 14px;")
        brand.addWidget(b_lbl)
        brand.addStretch()
        side_l.addLayout(brand)

        self.nav_buttons.clear()
        for idx, (_key, ico_name, en_lbl, th_lbl) in enumerate(NAV_ITEMS):
            btn = QPushButton(self._tr(en_lbl, th_lbl))
            btn.setObjectName("NavItem")
            btn.setIcon(render_icon(ico_name, c["icon"], 16))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self._switch_page(i))
            side_l.addWidget(btn)
            self.nav_buttons.append(btn)

        # Subtle separator before external tool link
        sep = QFrame()
        sep.setObjectName("GroupDivider")
        side_l.addSpacing(6)
        side_l.addWidget(sep)
        side_l.addSpacing(6)

        drv_nav = QPushButton(self._tr("Driver Manager", "จัดการไดรเวอร์"))
        drv_nav.setObjectName("NavItem")
        drv_nav.setIcon(render_icon("chip", c["icon"], 16))
        drv_nav.setCursor(Qt.CursorShape.PointingHandCursor)
        drv_nav.clicked.connect(self._open_driver_manager)
        side_l.addWidget(drv_nav)

        side_l.addStretch()

        self.autostart_chk = QCheckBox(self._tr("Show on startup", "เปิดเมื่อเริ่มเครื่อง"))
        self.autostart_chk.setChecked(self._autostart_checked)
        self.autostart_chk.toggled.connect(self._on_autostart_toggled)
        side_l.addWidget(self.autostart_chk)

        body_row.addWidget(sidebar)

        # Right pane: subtle top utility bar + stacked pages
        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(0)

        top_strip = QHBoxLayout()
        top_strip.setContentsMargins(24, 10, 18, 4)
        top_strip.addStretch()

        lang_btn = QToolButton()
        lang_btn.setObjectName("FlatToolButton")
        lang_btn.setText("ไทย" if self.lang == "en" else "EN")
        lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lang_btn.clicked.connect(self._toggle_language)
        top_strip.addWidget(lang_btn)

        theme_btn = QToolButton()
        theme_btn.setObjectName("FlatToolButton")
        theme_btn.setIcon(render_icon("moon" if self.theme_mode == "light" else "sun", c["icon"], 15))
        theme_btn.setToolTip(self._tr("Switch Light / Dark theme", "สลับธีมสว่าง / มืด"))
        theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        theme_btn.clicked.connect(self._toggle_theme)
        top_strip.addWidget(theme_btn)

        right_col.addLayout(top_strip)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_overview_page())
        self.stack.addWidget(
            self._build_catalog_page(
                self._tr("Web Browsers", "เว็บเบราว์เซอร์"),
                self._tr(
                    "Firefox ESR stays installed as a safe fallback. Add any browser you prefer.",
                    "ระบบมี Firefox ESR ติดตั้งไว้ให้แล้ว สามารถเลือกเพิ่มเบราว์เซอร์อื่นด้านล่างได้",
                ),
                self._tr("Available Browsers", "เบราว์เซอร์ที่รองรับ"),
                BROWSER_OPTIONS,
            )
        )
        self.stack.addWidget(
            self._build_catalog_page(
                self._tr("Terminals & Fish Shell", "เทอร์มินัลและ Fish Shell"),
                self._tr(
                    "Konsole opens directly into Fish with Sila branding. Add another terminal anytime.",
                    "Konsole ถูกตั้งค่าให้เปิดเข้า Fish shell พร้อมโลโก้ Sila ไว้แล้ว หรือติดตั้งเทอร์มินัลอื่นเพิ่มได้",
                ),
                self._tr("Terminal Emulators", "โปรแกรมเทอร์มินัล"),
                TERMINAL_OPTIONS,
            )
        )
        self.stack.addWidget(
            self._build_catalog_page(
                self._tr("Software Packs", "ชุดโปรแกรมตามสายงาน"),
                self._tr(
                    "Install only the bundles you actually need to keep your system lean.",
                    "เลือกติดตั้งเฉพาะชุดโปรแกรมที่ต้องใช้จริง เพื่อให้ระบบคลีนและลื่นไหล",
                ),
                self._tr("Optional Bundles", "ชุดโปรแกรมเสริม"),
                ROLE_PACKS,
            )
        )
        self.stack.addWidget(self._build_system_page())
        right_col.addWidget(self.stack, stretch=1)

        body_row.addLayout(right_col, stretch=1)
        root_v.addLayout(body_row, stretch=1)

        # Collapsible command output drawer (hidden by default)
        self.log_drawer = QPlainTextEdit()
        self.log_drawer.setObjectName("LogDrawer")
        self.log_drawer.setReadOnly(True)
        self.log_drawer.setFixedHeight(88)
        self.log_drawer.setPlainText("\n".join(self._log_lines))
        self.log_drawer.setVisible(self._log_visible)
        root_v.addWidget(self.log_drawer)

        # Native quiet bottom status bar
        status_bar = QFrame()
        status_bar.setObjectName("StatusBar")
        sb_l = QHBoxLayout(status_bar)
        sb_l.setContentsMargins(14, 5, 12, 5)
        sb_l.setSpacing(8)

        default_status = (
            self._tr("Preview mode — actions are simulated safely", "โหมดพรีวิว — จำลองคำสั่งโดยไม่เปลี่ยนแปลงเครื่อง")
            if self.backend.demo_mode
            else self._tr("Sila Linux 1.0 • Ready", "Sila Linux 1.0 • พร้อมใช้งาน")
        )
        self.status_lbl = QLabel(default_status)
        self.status_lbl.setObjectName("StatusBarText")
        sb_l.addWidget(self.status_lbl, stretch=1)

        log_btn = QToolButton()
        log_btn.setObjectName("FlatToolButton")
        log_btn.setText(self._tr("Output", "บันทึกคำสั่ง"))
        log_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        log_btn.clicked.connect(self._toggle_log)
        sb_l.addWidget(log_btn)

        root_v.addWidget(status_bar)
        self.setCentralWidget(root)
        self._switch_page(self._current_page)

    def _wrap_scroll(self, inner: QWidget) -> QScrollArea:
        inner.setObjectName("ScrollContent")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _build_overview_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 6, 26, 20)
        layout.setSpacing(16)

        # Calm header
        hero = QVBoxLayout()
        hero.setSpacing(3)
        title = QLabel(self._tr("Welcome to Sila Linux", "ยินดีต้อนรับสู่ Sila Linux"))
        title.setObjectName("PageTitle")
        sub = QLabel(
            self._tr(
                "Debian 13 (Trixie) configured for everyday work, gaming, and personal computing.",
                "พื้นฐาน Debian 13 ที่ปรับแต่งมาให้พอดีสำหรับงานเอกสาร เล่นเกม และการใช้งานประจำวัน",
            )
        )
        sub.setObjectName("PageSubtitle")
        sub.setWordWrap(True)
        hero.addWidget(title)
        hero.addWidget(sub)
        layout.addLayout(hero)

        # 2x2 Quick Start grid
        grid_lbl = QLabel(self._tr("Quick Setup", "ตั้งค่าเริ่มต้น"))
        grid_lbl.setObjectName("GroupHeader")
        layout.addWidget(grid_lbl)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)
        grid.addWidget(
            make_quick_tile(
                "chip",
                self._tr("Hardware Drivers", "ไดรเวอร์การ์ดจอและ Wi-Fi"),
                self._tr("Check NVIDIA, AMD, Intel & Wi-Fi", "สแกนและลงไดรเวอร์อย่างเป็นทางการ"),
                self.theme_mode,
                self._open_driver_manager,
                self,
            ),
            0, 0,
        )
        grid.addWidget(
            make_quick_tile(
                "globe",
                self._tr("Web Browsers", "เลือกเว็บเบราว์เซอร์"),
                self._tr("Firefox included; add Brave or Chromium", "มี Firefox พร้อมใช้ หรือลงตัวอื่นเพิ่ม"),
                self.theme_mode,
                lambda: self._switch_page(1),
                self,
            ),
            0, 1,
        )
        grid.addWidget(
            make_quick_tile(
                "box",
                self._tr("Software Packs", "ชุดโปรแกรมตามสายงาน"),
                self._tr("Gaming, Office, or Creator bundles", "ชุดสายเกม งานเอกสาร หรือครีเอเตอร์"),
                self.theme_mode,
                lambda: self._switch_page(3),
                self,
            ),
            1, 0,
        )
        grid.addWidget(
            make_quick_tile(
                "sliders",
                self._tr("Kernel & Keyboard", "เคอร์เนลและปุ่มเปลี่ยนภาษา"),
                self._tr("Standard vs. Liquorix & Super+Space", "สลับเคอร์เนลและตั้งปุ่มภาษาไทย-อังกฤษ"),
                self.theme_mode,
                lambda: self._switch_page(4),
                self,
            ),
            1, 1,
        )
        layout.addLayout(grid)

        # Compact system details grouped list
        summary = self.backend.get_system_summary()
        info_group = GroupedListBox(self)
        for label, value in [
            (self._tr("System", "ระบบ"), summary["os"]),
            (self._tr("Kernel", "เคอร์เนล"), summary["kernel"]),
            (self._tr("Desktop & Shell", "เดสก์ท็อปและเชลล์"), f"{summary['desktop']} • {summary['shell']}"),
            (self._tr("Recovery", "ระบบกู้คืน"), summary["snapshots"]),
        ]:
            row = QWidget()
            row.setObjectName("RowContainer")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 9, 14, 9)
            k = QLabel(label)
            k.setObjectName("RowSubtitle")
            k.setFixedWidth(135)
            v = QLabel(value)
            v.setStyleSheet("font-size: 12.5px;")
            rl.addWidget(k)
            rl.addWidget(v, stretch=1)
            info_group.add_row(row)

        layout.addWidget(make_group_section(self._tr("This Computer", "ข้อมูลเครื่องนี้"), info_group))
        layout.addStretch()
        return self._wrap_scroll(page)

    def _build_catalog_page(
        self,
        title_txt: str,
        subtitle_txt: str,
        group_title: str,
        items: list,
    ) -> QWidget:
        c = PALETTES[self.theme_mode]
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 6, 26, 20)
        layout.setSpacing(14)

        t_lbl = QLabel(title_txt)
        t_lbl.setObjectName("PageTitle")
        s_lbl = QLabel(subtitle_txt)
        s_lbl.setObjectName("PageSubtitle")
        s_lbl.setWordWrap(True)
        layout.addWidget(t_lbl)
        layout.addWidget(s_lbl)

        group = GroupedListBox(self)
        for name, desc_en, desc_th, info_txt, source, pkgs in items:
            if source == "installed":
                badge_wrap = QWidget()
                badge_wrap.setStyleSheet("background-color: transparent;")
                bl = QHBoxLayout(badge_wrap)
                bl.setContentsMargins(0, 0, 0, 0)
                bl.setSpacing(5)
                ico = QLabel()
                ico.setPixmap(render_icon("check", c["ok_text"], 14).pixmap(14, 14))
                lbl = QLabel(self._tr("Installed", "ติดตั้งแล้ว"))
                lbl.setObjectName("StatusOk")
                bl.addWidget(ico)
                bl.addWidget(lbl)
                action: QWidget = badge_wrap
            else:
                btn = QPushButton(self._tr("Install", "ติดตั้ง"))
                btn.setObjectName("SecondaryButton")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _, s=source, p=pkgs, n=name: self._install_item(n, s, p))
                action = btn

            group.add_row(
                make_setting_row(
                    name,
                    self._tr(desc_en, desc_th),
                    action_widget=action,
                    info_text=info_txt,
                    mode=self.theme_mode,
                    parent=self,
                )
            )

        layout.addWidget(make_group_section(group_title, group))
        layout.addStretch()
        return self._wrap_scroll(page)

    def _build_system_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 6, 26, 20)
        layout.setSpacing(14)

        t_lbl = QLabel(self._tr("Kernel & Keyboard Input", "เคอร์เนลและการเปลี่ยนภาษา"))
        t_lbl.setObjectName("PageTitle")
        s_lbl = QLabel(
            self._tr(
                "Configure your language toggle shortcut or switch between the two bundled offline kernels.",
                "ตั้งค่าปุ่มสลับภาษาไทย-อังกฤษ หรือเลือกเคอร์เนลหลักที่ต้องการใช้งาน",
            )
        )
        s_lbl.setObjectName("PageSubtitle")
        s_lbl.setWordWrap(True)
        layout.addWidget(t_lbl)
        layout.addWidget(s_lbl)

        # Keyboard shortcut grouped box
        kb_group = GroupedListBox(self)
        kb_inner = QWidget()
        kb_inner.setObjectName("RowContainer")
        kb_l = QVBoxLayout(kb_inner)
        kb_l.setContentsMargins(14, 12, 14, 12)
        kb_l.setSpacing(8)

        self.shortcut_group = QButtonGroup(self)
        for idx, (key, (_xkb, en_name, th_name)) in enumerate(INPUT_SHORTCUTS.items()):
            rb = QRadioButton(self._tr(en_name, th_name))
            rb.setProperty("shortcut_key", key)
            if idx == 0:
                rb.setChecked(True)
            self.shortcut_group.addButton(rb)
            kb_l.addWidget(rb)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        apply_kb = QPushButton(self._tr("Apply Shortcut", "บันทึก"))
        apply_kb.setObjectName("PrimaryButton")
        apply_kb.setCursor(Qt.CursorShape.PointingHandCursor)
        apply_kb.clicked.connect(self._apply_shortcut)
        btn_row.addWidget(apply_kb)
        kb_l.addLayout(btn_row)
        kb_group.add_row(kb_inner)

        layout.addWidget(
            make_group_section(
                self._tr("Input Switch Shortcut (English / Thai)", "ปุ่มสลับภาษา (อังกฤษ / ไทย)"),
                kb_group,
            )
        )

        # Kernel grouped box
        kern_group = GroupedListBox(self)

        std_btn = QPushButton(self._tr("Use Default", "ใช้ตัวมาตรฐาน"))
        std_btn.setObjectName("SecondaryButton")
        std_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        std_btn.clicked.connect(lambda: self._select_kernel("Debian Standard Kernel", "linux-image-amd64"))
        kern_group.add_row(
            make_setting_row(
                self._tr("Debian Standard Kernel", "Debian Standard Kernel (มาตรฐาน)"),
                self._tr(
                    "Maximum stability and predictable security updates for daily work.",
                    "เสถียรสูงสุด อัปเดตสม่ำเสมอ เหมาะกับงานเอกสารและใช้งานทั่วไป",
                ),
                action_widget=std_btn,
                info_text=self._tr(
                    "Official Debian 13 kernel. Both kernels remain selectable from GRUB at boot.",
                    "เคอร์เนลหลักของ Debian 13 และสามารถสลับเลือกเคอร์เนลอื่นในหน้าบูต GRUB ได้ตลอดเวลา",
                ),
                mode=self.theme_mode,
                parent=self,
            )
        )

        liq_btn = QPushButton(self._tr("Set as Default", "ตั้งเป็นค่าเริ่มต้น"))
        liq_btn.setObjectName("PrimaryButton")
        liq_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        liq_btn.clicked.connect(lambda: self._select_kernel("Liquorix Kernel", "linux-image-liquorix-amd64"))
        kern_group.add_row(
            make_setting_row(
                self._tr("Liquorix Kernel (Zen-based)", "Liquorix Kernel (สาย Zen)"),
                self._tr(
                    "Desktop-tuned kernel for lower latency, smoother gaming, and media responsiveness.",
                    "เคอร์เนลตระกูล Zen สำหรับ Debian ตอบสนองไว เล่นเกมและมัลติมีเดียลื่นขึ้น",
                ),
                action_widget=liq_btn,
                info_text=self._tr(
                    "Bundled offline in the Sila Linux ISO. Derived from the Zen kernel patchset for Debian.",
                    "ติดตั้งมาพร้อมใน ISO แบบออฟไลน์ สร้างจากแพตช์ชุดเดียวกับ Zen Kernel สำหรับ Debian โดยเฉพาะ",
                ),
                mode=self.theme_mode,
                parent=self,
            )
        )

        layout.addWidget(make_group_section(self._tr("Linux Kernel (Bundled Offline)", "เลือก Linux Kernel"), kern_group))
        layout.addStretch()
        return self._wrap_scroll(page)

    def _switch_page(self, index: int) -> None:
        self._current_page = index
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _append_log(self, msg: str) -> None:
        self._log_lines.append(msg)
        self.log_drawer.appendPlainText(msg)
        self.status_lbl.setText(msg)

    def _toggle_log(self) -> None:
        self._log_visible = not self._log_visible
        self.log_drawer.setVisible(self._log_visible)

    def _toggle_language(self) -> None:
        self.lang = "th" if self.lang == "en" else "en"
        self._apply_theme_and_build()

    def _toggle_theme(self) -> None:
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        self._apply_theme_and_build()

    def _on_autostart_toggled(self, checked: bool) -> None:
        self._autostart_checked = checked
        self._append_log(self.backend.set_autostart_welcome(checked))

    def _open_driver_manager(self) -> None:
        self.driver_window = DriverManagerWindow(
            backend=self.backend,
            lang=self.lang,
            theme_mode=self.theme_mode,
        )
        self.driver_window.show()
        self.driver_window.raise_()

    def _install_item(self, name: str, source: str, pkgs: list[str]) -> None:
        cmd = build_apt_install_command(pkgs, use_pkexec=True) if source == "apt" else build_flatpak_install_command(pkgs)
        self.backend.run_command(cmd, on_log=self._append_log)
        if not self._log_visible:
            self._toggle_log()

    def _apply_shortcut(self) -> None:
        checked = self.shortcut_group.checkedButton()
        if checked is None:
            return
        self.backend.set_input_shortcut(str(checked.property("shortcut_key")), on_log=self._append_log)

    def _select_kernel(self, label: str, pkg: str) -> None:
        cmd = build_apt_install_command([pkg], use_pkexec=True)
        self._append_log(f"Switching default kernel to {label}...")
        self.backend.run_command(cmd, on_log=self._append_log)
        if not self._log_visible:
            self._toggle_log()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sila Welcome Hub")
    parser.add_argument("--demo", action="store_true", help="Run in safe preview mode")
    parser.add_argument("--lang", choices=["en", "th"], default="en")
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    args = parser.parse_args(argv)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    backend = SilaSystemBackend(demo_mode=True if args.demo else None)
    win = WelcomeHubWindow(backend=backend, lang=args.lang, theme_mode=args.theme)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

# SPDX-License-Identifier: GPL-3.0-or-later
"""
Sila Linux — Shared System Backend
Provides safe, testable wrappers for APT, Flatpak, PCI hardware detection,
keyboard layout switching, and kernel selection.

Automatically switches to safe Dry-Run / Preview mode on non-Linux hosts
or when --demo is passed.
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class HardwareDriverItem:
    category: str          # "GPU", "Wireless", "Printer"
    device_name: str
    vendor: str
    current_driver: str
    recommended_pkg: str | None
    status: str            # "Ready", "Action Recommended", "Optional"
    summary_en: str
    summary_th: str


@dataclass(frozen=True)
class CommandResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    simulated: bool = False


INPUT_SHORTCUTS: dict[str, tuple[str, str, str]] = {
    "super_space": (
        "grp:win_space_toggle",
        "Super + Space (Default)",
        "Super + Space (ค่าเริ่มต้น)",
    ),
    "grave": (
        "grp:grave_toggle",
        "~ Grave / Tilde Key",
        "ปุ่ม ~ (ตัวหนอน)",
    ),
    "alt_shift": (
        "grp:alt_shift_toggle",
        "Alt + Shift",
        "Alt + Shift",
    ),
}


def is_linux_host() -> bool:
    return platform.system().lower() == "linux"


def parse_lspci_devices(lspci_output: str) -> list[HardwareDriverItem]:
    """
    Parse `lspci -nn` output into clean, user-readable driver recommendations.
    """
    items: list[HardwareDriverItem] = []

    for raw_line in lspci_output.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        lower = line.lower()

        # Graphics controllers
        if "vga compatible controller" in lower or "3d controller" in lower:
            name = _clean_pci_description(line)
            if "nvidia" in lower:
                items.append(
                    HardwareDriverItem(
                        category="GPU",
                        device_name=name,
                        vendor="NVIDIA",
                        current_driver="nouveau (open-source)",
                        recommended_pkg="nvidia-driver",
                        status="Action Recommended",
                        summary_en=(
                            "Official Debian proprietary NVIDIA driver. Recommended for "
                            "full 3D gaming performance, Wayland smoothness, and hardware video decoding."
                        ),
                        summary_th=(
                            "ไดรเวอร์ NVIDIA อย่างเป็นทางการจากคลัง Debian แนะนำให้ติดตั้งเพื่อประสิทธิภาพการเล่นเกม "
                            "ความลื่นไหลของหน้าจอ และการถอดรหัสวิดีโอเต็มรูปแบบ"
                        ),
                    )
                )
            elif re.search(r"\b(amd|ati|radeon)\b", lower):
                items.append(
                    HardwareDriverItem(
                        category="GPU",
                        device_name=name,
                        vendor="AMD",
                        current_driver="amdgpu + Mesa (built-in)",
                        recommended_pkg=None,
                        status="Ready",
                        summary_en=(
                            "Open-source AMDGPU & Mesa Vulkan drivers are built into Sila Linux. "
                            "No proprietary installation required."
                        ),
                        summary_th=(
                            "ไดรเวอร์ AMDGPU และ Mesa Vulkan ติดตั้งมากับระบบเรียบร้อยแล้ว "
                            "พร้อมใช้งานและเล่นเกมได้ทันทีโดยไม่ต้องลงเพิ่ม"
                        ),
                    )
                )
            elif "intel" in lower:
                items.append(
                    HardwareDriverItem(
                        category="GPU",
                        device_name=name,
                        vendor="Intel",
                        current_driver="i915 / xe + Mesa (built-in)",
                        recommended_pkg=None,
                        status="Ready",
                        summary_en=(
                            "Open-source Intel graphics drivers and firmware are preinstalled and active."
                        ),
                        summary_th=(
                            "ไดรเวอร์การ์ดจอ Intel และเฟิร์มแวร์ติดตั้งพร้อมใช้งานเรียบร้อยแล้ว"
                        ),
                    )
                )

        # Wireless controllers
        elif "network controller" in lower or "wireless" in lower:
            name = _clean_pci_description(line)
            if "broadcom" in lower:
                items.append(
                    HardwareDriverItem(
                        category="Wireless",
                        device_name=name,
                        vendor="Broadcom",
                        current_driver="b43 / wl",
                        recommended_pkg="broadcom-sta-dkms",
                        status="Action Recommended",
                        summary_en=(
                            "Broadcom Wi-Fi chipsets often require the official DKMS driver "
                            "package for stable 5 GHz connections."
                        ),
                        summary_th=(
                            "ชิป Wi-Fi ของ Broadcom แนะนำให้ลงแพ็กเกจไดรเวอร์ DKMS เพื่อความเสถียรของสัญญาณ"
                        ),
                    )
                )
            elif "realtek" in lower:
                items.append(
                    HardwareDriverItem(
                        category="Wireless",
                        device_name=name,
                        vendor="Realtek",
                        current_driver="rtw88 / rtw89 (firmware-realtek)",
                        recommended_pkg="firmware-realtek",
                        status="Ready",
                        summary_en=(
                            "Realtek wireless firmware is included in Sila Linux. "
                            "Reinstall only if wireless fails to initialize."
                        ),
                        summary_th=(
                            "เฟิร์มแวร์ Wi-Fi Realtek ถูกติดตั้งมาให้แล้วในระบบ "
                            "สามารถกดซ่อมแซมแพ็กเกจได้หากเชื่อมต่อไม่ได้"
                        ),
                    )
                )
            elif "intel" in lower:
                items.append(
                    HardwareDriverItem(
                        category="Wireless",
                        device_name=name,
                        vendor="Intel",
                        current_driver="iwlwifi (built-in)",
                        recommended_pkg=None,
                        status="Ready",
                        summary_en="Intel Wi-Fi and Bluetooth firmware are active out of the box.",
                        summary_th="ไดรเวอร์และเฟิร์มแวร์ Intel Wi-Fi / Bluetooth พร้อมใช้งานแล้ว",
                    )
                )

    return items


def _clean_pci_description(line: str) -> str:
    # Strip PCI bus prefix (e.g. "01:00.0 VGA compatible controller [0300]: ")
    parts = line.split(": ", 1)
    desc = parts[1] if len(parts) == 2 else line
    # Strip trailing PCI IDs like [10de:2504] (rev a1)
    desc = re.sub(r"\s*\[[0-9a-fA-F]{4}:[0-9a-fA-F]{4}\]", "", desc)
    desc = re.sub(r"\s*\(rev [^)]+\)", "", desc)
    return desc.strip()


def build_apt_install_command(packages: list[str], use_pkexec: bool = True) -> list[str]:
    if not packages:
        raise ValueError("packages list must not be empty")
    for pkg in packages:
        if not re.fullmatch(r"[a-z0-9][a-z0-9+.\-]+", pkg):
            raise ValueError(f"Invalid Debian package name: {pkg}")
    prefix = ["pkexec"] if use_pkexec else []
    return [*prefix, "apt-get", "install", "-y", *packages]


def build_flatpak_install_command(app_ids: list[str]) -> list[str]:
    if not app_ids:
        raise ValueError("app_ids list must not be empty")
    for app_id in app_ids:
        if not re.fullmatch(r"[A-Za-z0-9_.\-]+", app_id):
            raise ValueError(f"Invalid Flatpak application ID: {app_id}")
    return ["flatpak", "install", "-y", "flathub", *app_ids]


class SilaSystemBackend:
    """Executes or safely simulates Sila Linux administrative actions."""

    def __init__(self, demo_mode: bool | None = None) -> None:
        if demo_mode is None:
            self.demo_mode = not is_linux_host()
        else:
            self.demo_mode = demo_mode

    def get_system_summary(self) -> dict[str, str]:
        if self.demo_mode:
            return {
                "os": "Sila Linux 1.0 (Trixie) [Preview Mode]",
                "kernel": "6.12-amd64 (Standard Debian) • Liquorix Ready",
                "desktop": "KDE Plasma 6 (Wayland)",
                "snapshots": "Btrfs + Snapper (Last 3 APT snapshots, Quiet)",
                "shell": "fish (interactive) • /bin/bash (login)",
            }

        os_name = "Sila Linux"
        os_release = Path("/etc/os-release")
        if os_release.exists():
            for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("PRETTY_NAME="):
                    os_name = line.split("=", 1)[1].strip().strip('"')
                    break

        desktop = os.environ.get("XDG_CURRENT_DESKTOP", "Unknown Desktop")
        session = os.environ.get("XDG_SESSION_TYPE", "")
        if session:
            desktop = f"{desktop} ({session.capitalize()})"

        snap_state = "Not configured (ext4)"
        if Path("/etc/snapper/configs/root").exists():
            snap_state = "Active (Btrfs + Snapper, max 3 APT snapshots)"

        return {
            "os": os_name,
            "kernel": platform.release(),
            "desktop": desktop,
            "snapshots": snap_state,
            "shell": "fish (interactive) • /bin/bash (login)",
        }

    def scan_hardware(self) -> list[HardwareDriverItem]:
        if self.demo_mode or not shutil.which("lspci"):
            sample_lspci = "\n".join([
                "01:00.0 VGA compatible controller [0300]: NVIDIA Corporation GA106 [GeForce RTX 3060] [10de:2504] (rev a1)",
                "00:02.0 VGA compatible controller [0300]: Intel Corporation Alder Lake-P Integrated Graphics [8086:46a6] (rev 0c)",
                "02:00.0 Network controller [0280]: Intel Corporation Wi-Fi 6E AX211 160MHz [8086:51f0] (rev 01)",
            ])
            return parse_lspci_devices(sample_lspci)

        proc = subprocess.run(
            ["lspci", "-nn"],
            capture_output=True,
            text=True,
            check=False,
        )
        return parse_lspci_devices(proc.stdout)

    def run_command(
        self,
        cmd: list[str],
        on_log: Callable[[str], None] | None = None,
    ) -> CommandResult:
        cmd_str = " ".join(cmd)
        if self.demo_mode:
            msg = f"[Preview Mode] Would run: {cmd_str}"
            if on_log:
                on_log(msg)
            return CommandResult(command=cmd, returncode=0, stdout=msg, stderr="", simulated=True)

        if on_log:
            on_log(f"Running: {cmd_str}")
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if on_log:
            if proc.stdout.strip():
                on_log(proc.stdout.strip())
            if proc.stderr.strip():
                on_log(proc.stderr.strip())
        return CommandResult(
            command=cmd,
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            simulated=False,
        )

    def set_input_shortcut(
        self,
        shortcut_key: str,
        on_log: Callable[[str], None] | None = None,
    ) -> CommandResult:
        if shortcut_key not in INPUT_SHORTCUTS:
            raise ValueError(f"Unknown shortcut key: {shortcut_key}")
        xkb_option = INPUT_SHORTCUTS[shortcut_key][0]
        kxkbrc = Path.home() / ".config" / "kxkbrc"

        if self.demo_mode:
            msg = f"[Preview Mode] Would update {kxkbrc} with Options={xkb_option}"
            if on_log:
                on_log(msg)
            return CommandResult(["kwriteconfig6", "--file", "kxkbrc"], 0, msg, "", simulated=True)

        kxkbrc.parent.mkdir(parents=True, exist_ok=True)
        content = (
            "[Layout]\n"
            "DisplayNames=,\n"
            "LayoutList=us,th\n"
            f"Options={xkb_option}\n"
            "ResetOldOptions=true\n"
            "Use=true\n"
            "VariantList=,\n"
        )
        kxkbrc.write_text(content, encoding="utf-8")
        if on_log:
            on_log(f"Updated {kxkbrc} -> Options={xkb_option}")
        return CommandResult(["write", str(kxkbrc)], 0, f"Set {xkb_option}", "", simulated=False)

    def set_autostart_welcome(self, enabled: bool) -> str:
        desktop_file = Path.home() / ".config" / "autostart" / "sila-welcome.desktop"
        if self.demo_mode:
            state = "enabled" if enabled else "disabled"
            return f"[Preview Mode] Autostart {state} ({desktop_file})"

        if enabled:
            desktop_file.parent.mkdir(parents=True, exist_ok=True)
            desktop_file.write_text(
                "[Desktop Entry]\n"
                "Type=Application\n"
                "Name=Sila Welcome\n"
                "Exec=/usr/bin/sila-welcome\n"
                "Icon=/usr/share/sila/branding/sila-logo.svg\n"
                "Terminal=false\n"
                "X-GNOME-Autostart-enabled=true\n",
                encoding="utf-8",
            )
            return "Sila Welcome will launch on next login."

        if desktop_file.exists():
            desktop_file.unlink()
        return "Sila Welcome autostart disabled."

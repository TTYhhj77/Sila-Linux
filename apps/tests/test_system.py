"""
Automated tests for Sila Linux system backend, hardware parser, and config files.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from apps.sila_common.system import (
    INPUT_SHORTCUTS,
    SilaSystemBackend,
    build_apt_install_command,
    build_flatpak_install_command,
    parse_lspci_devices,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_parse_lspci_detects_nvidia_amd_intel_and_wifi() -> None:
    sample = "\n".join([
        "01:00.0 VGA compatible controller [0300]: NVIDIA Corporation GA106 [GeForce RTX 3060] [10de:2504] (rev a1)",
        "00:02.0 VGA compatible controller [0300]: Intel Corporation Alder Lake-P Integrated Graphics [8086:46a6] (rev 0c)",
        "03:00.0 VGA compatible controller [0300]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 22 [Radeon RX 6700 XT] [1002:73df] (rev c1)",
        "04:00.0 Network controller [0280]: Broadcom Inc. BCM4360 802.11ac [14e4:43a0] (rev 03)",
        "05:00.0 Network controller [0280]: Intel Corporation Wi-Fi 6E AX211 [8086:51f0] (rev 01)",
    ])
    items = parse_lspci_devices(sample)
    assert len(items) == 5

    nvidia = next(i for i in items if i.vendor == "NVIDIA")
    assert nvidia.recommended_pkg == "nvidia-driver"
    assert nvidia.status == "Action Recommended"

    intel_gpu = next(i for i in items if i.category == "GPU" and i.vendor == "Intel")
    assert "i915" in intel_gpu.current_driver
    assert intel_gpu.status == "Ready"

    amd = next(i for i in items if i.vendor == "AMD")
    assert amd.recommended_pkg is None
    assert amd.status == "Ready"

    broadcom = next(i for i in items if i.vendor == "Broadcom")
    assert broadcom.recommended_pkg == "broadcom-sta-dkms"

    intel_wifi = next(i for i in items if i.category == "Wireless" and i.vendor == "Intel")
    assert intel_wifi.status == "Ready"


def test_command_builders_validate_inputs() -> None:
    assert build_apt_install_command(["nvidia-driver"]) == [
        "pkexec", "apt-get", "install", "-y", "nvidia-driver"
    ]
    assert build_flatpak_install_command(["com.brave.Browser"]) == [
        "flatpak", "install", "-y", "flathub", "com.brave.Browser"
    ]

    with pytest.raises(ValueError):
        build_apt_install_command(["nvidia-driver; rm -rf /"])
    with pytest.raises(ValueError):
        build_flatpak_install_command(["bad id with spaces"])


def test_demo_backend_simulates_safely() -> None:
    backend = SilaSystemBackend(demo_mode=True)
    summary = backend.get_system_summary()
    assert "Sila Linux" in summary["os"]
    assert "Btrfs" in summary["snapshots"]

    logs: list[str] = []
    res = backend.run_command(["pkexec", "apt-get", "install", "-y", "kitty"], on_log=logs.append)
    assert res.simulated is True
    assert res.returncode == 0
    assert any("Preview Mode" in line for line in logs)

    for key in INPUT_SHORTCUTS:
        sc = backend.set_input_shortcut(key)
        assert sc.simulated is True
        assert sc.returncode == 0


def test_calamares_yaml_configs_are_valid() -> None:
    yaml_files = sorted(
        list((REPO_ROOT / "calamares").rglob("*.conf"))
        + list((REPO_ROOT / "calamares").rglob("*.yaml"))
        + list((REPO_ROOT / "calamares").rglob("*.desc"))
    )
    assert len(yaml_files) >= 20, f"Expected complete Calamares configs, found {len(yaml_files)}"
    for path in yaml_files:
        parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert parsed is not None, f"Empty YAML in {path}"


def test_fastfetch_config_is_valid_json() -> None:
    cfg = REPO_ROOT / "assets/fastfetch/config.jsonc"
    data = json.loads(cfg.read_text(encoding="utf-8"))
    assert data["logo"]["type"] == "file"
    assert "os" in data["modules"]
    assert "kernel" in data["modules"]


def test_linux_shell_scripts_use_lf_line_endings() -> None:
    shell_files = [
        REPO_ROOT / "build/build-iso.sh",
        REPO_ROOT / "build/auto/config",
        REPO_ROOT / "build/config/hooks/live/0100-liquorix-and-flatpak.hook.chroot",
        REPO_ROOT / "build/config/hooks/live/0200-sila-defaults.hook.chroot",
    ]
    for path in shell_files:
        raw = path.read_bytes()
        assert b"\r\n" not in raw, f"CRLF found in Linux script: {path}"

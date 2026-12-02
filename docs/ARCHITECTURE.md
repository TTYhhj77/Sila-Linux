# Sila Linux — System Architecture

This document defines the technical specification for **Sila Linux** (`amd64` / `x86_64`), a general-purpose personal desktop distribution based on **Debian 13 (`trixie`)**.

## 1. Core Principles

- **Balanced Footprint:** Neither minimal/barebones nor heavy/bloated. Targets ~2.7–3.3 GB for the Live ISO (`zstd` SquashFS compression).
- **Universal Hardware Support:** Built for general desktop and laptop hardware (Intel, AMD, NVIDIA) via Debian `non-free-firmware`.
- **Smooth, Predictable Operation:** Tuned for low-latency desktop responsiveness, clean recovery, and minimal friction for users moving from Windows.

## 2. Base System & Packaging

- **Base:** Debian 13 (`trixie`, `amd64`) with `main`, `contrib`, `non-free`, and `non-free-firmware` enabled.
- **Desktop Applications:** **Flatpak** with **Flathub** preconfigured (no Snap).
- **Default Browser:** **Firefox ESR** (installed out of the box as a reliable baseline; additional browsers can be installed via `Sila Welcome`).

## 3. Performance & Smoothness Stack

To prevent desktop stutter, audio glitches, or hard freezes under memory pressure:

- **Memory Management:** `systemd-zram-generator` (`zstd`, 50% of RAM up to 8 GB) + `earlyoom` so runaway apps never freeze the desktop.
- **Audio & Bluetooth:** `PipeWire` + `WirePlumber` for low-latency audio and modern Bluetooth headset profiles.
- **Power Management:** `power-profiles-daemon` integrated with KDE/GNOME power controls.
- **Graphics & Display:** KDE Plasma 6 on Wayland by default with `nvidia-drm.modeset=1` enabled in GRUB defaults for tear-free NVIDIA sessions.
- **Sysctl Defaults:** Conservative desktop tuning (`vm.swappiness=100` paired with zRAM, `vm.vfs_cache_pressure=50`, `vm.page-cluster=0`).

## 4. Kernels (Included Offline in Live ISO)

Both kernels are bundled inside the Live ISO so users can choose without an active internet connection. Each option in the installer includes a short plain-language explanation:

1. **Debian Standard Kernel (Default):**
   - Official Debian kernel (`linux-image-amd64`). Prioritizes stability, predictable updates, and broad compatibility for work and everyday use.
2. **Liquorix Kernel (Zen-based):**
   - Desktop-tuned kernel (`linux-image-liquorix-amd64`) derived from the Zen patchset. Optimizes interactive responsiveness, frame pacing, and low-latency workloads for gaming and media.

## 5. Desktop Environments

- **Default (Live ISO & Offline Install):** **KDE Plasma 6** — familiar layout, strong Wayland and high-refresh-rate display support, and balanced resource usage.
- **Optional Netinstall Profiles (via Calamares):**
  - **GNOME:** Minimal, distraction-free workflow.
  - **XFCE:** Lightweight, low-memory footprint for older hardware.

## 6. Terminal & Shell Experience

- **Interactive Shell:** **`fish`** preinstalled and configured with a fast, zero-dependency prompt (no broken Nerd Font boxes), syntax highlighting, autosuggestions, and practical abbreviations.
- **Session Stability:** `/bin/bash` remains the system POSIX login shell (`/etc/passwd`) so display managers and `/etc/profile` scripts never break. Terminal emulators (**Konsole**, **Kitty**, **Alacritty**) launch `/usr/bin/fish` interactively.
- **Terminal Branding:** **`fastfetch`** configured with the Sila Linux ASCII mark (`/usr/share/sila/fastfetch/`), toggleable via `~/.config/sila/quiet-terminal`.

## 7. Localization & Input

- **Primary Languages:** English, Thai, and major international languages.
- **Default Input Switch Shortcut:** `Super + Space` (`grp:win_space_toggle`), configurable in System Settings or `Sila Welcome` to `~` (Grave) or `Alt + Shift`.
- **Fonts:** `Noto Sans`, `Noto Sans Thai`, `Noto Sans Mono`, and `Noto Color Emoji` preinstalled for consistent rendering across UI, terminal, web, and documents.

## 8. Low-Overhead System Recovery (Snapshots)

To prevent unbootable states after driver changes or updates without nagging the user or wasting disk space:

- **Filesystem:** **Btrfs** with standard subvolumes (`@` for `/`, `@home` for `/home`) when using automatic partitioning.
- **Snapshot Engine:** **`snapper`** + **`grub-btrfs`** configured with strict retention limits:
  - Captures automatic `pre`/`post` snapshots only around `apt` system transactions (updates and driver installs).
  - No hourly or daily snapshot spam; retention capped to the **last 3 system snapshots** (auto-pruned).
  - Zero background popup notifications; if an issue occurs, users select **"Sila Linux Snapshots"** directly from the GRUB boot menu to roll back.

## 9. Custom Sila Applications (Python 3 + PyQt6)

Built with **PyQt6** to integrate natively with KDE Plasma 6 while staying clean on GNOME and XFCE. Both apps support a `--demo` / dry-run mode for safe previewing on non-Linux hosts.

### Sila Welcome Hub
Launched on first login (and accessible anytime from the application menu):
- **Overview:** System status summary (OS, Kernel, DE, Snapshots) and startup toggle.
- **Browsers:** Firefox (baseline) + one-click install for Brave, Chromium, or Vivaldi.
- **Terminals:** Konsole (default with `fish`) + optional Kitty or Alacritty.
- **Role Packs:** Optional bundles for Gaming (Steam, Lutris, GameMode, MangoHud), Work (LibreOffice / OnlyOffice), or Creation (OBS Studio, Krita).
- **System & Input:** Input shortcut switcher (`Super+Space`, `~`, `Alt+Shift`), Kernel switcher (Standard vs. Liquorix with plain-language info), and quick launch to Driver Manager.

### Sila Driver Manager
A lightweight open-source GUI wrapper around Debian hardware detection (`lspci`, `nvidia-detect`, `apt`):
- Detects NVIDIA/AMD/Intel GPUs, Wi-Fi/Bluetooth chipsets, and printers.
- Explains proprietary vs. open-source driver options in plain language and installs official Debian packages via `pkexec`.

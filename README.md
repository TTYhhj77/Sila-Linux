# Sila Linux

A practical, balanced personal desktop Linux distribution based on **Debian 13 (`trixie`)**.

Sila Linux is built for everyday computing—work, gaming, and daily tasks—without server-oriented installer prompts, heavy Snap bloat, or barebones DIY setup.

## Key Features

- **Graphical Live ISO & Installer:** Boots directly into a KDE Plasma 6 live session with the Calamares installer, dual-boot support alongside Windows, and English/Thai/international locales.
- **Balanced Desktop Choice:** KDE Plasma 6 by default (offline), with clean netinstall options for GNOME and XFCE. Uses Flatpak + Flathub instead of Snap.
- **Two Trusted Kernels Offline:** Choose between the **Debian Standard Kernel** (maximum stability) and **Liquorix Kernel** (Zen-based responsiveness for gaming/desktop), each with clear explanations.
- **Smooth by Default:** Preconfigured `zRAM`, `earlyoom`, `PipeWire`, `power-profiles-daemon`, and `nvidia-drm.modeset=1`.
- **Quiet Recovery:** Btrfs + `snapper` + `grub-btrfs` automatically keeps the last 3 `apt` system snapshots with zero popups and minimal disk usage.
- **Friendly Terminal:** Interactive **`fish`** shell with a fast, font-safe prompt and **`fastfetch`** Sila Linux branding, while keeping `/bin/bash` as the POSIX login shell for session stability.
- **Built-in Sila Tools:** Native PyQt6 **Sila Welcome Hub** (browser/terminal/role pack picker, input & kernel settings) and **Sila Driver Manager** (plain-language GPU/Wi-Fi/printer driver helper).

## Repository Layout

```text
apps/          # Sila Welcome Hub & Sila Driver Manager (Python 3 + PyQt6)
assets/        # Vector SVG logos, 4K wallpapers, and fastfetch config
build/         # Debian live-build ISO pipeline and package lists
calamares/     # Graphical installer modules, kernel/DE choices, and branding
config/        # System smoothness configs, snapper rules, and /etc/skel (fish/KDE)
docs/          # Architecture, branding, and build documentation
```

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Visual Identity & Branding](docs/BRANDING.md)
- [Building & Testing Guide](docs/BUILDING.md)
- [Third-Party Notices & Trademarks](THIRD_PARTY_NOTICES.md)

## License & Legal Notice

- **Code, build scripts, and configurations:** Licensed under the **GNU General Public License v3.0 or later (`GPL-3.0-or-later`)**. See [`LICENSE`](LICENSE).
- **Original branding assets and documentation:** Licensed under **CC BY-SA 4.0**.
- **Disclaimer:** Sila Linux is an independent distribution based on Debian 13 (`trixie`) and is not affiliated with or endorsed by the Debian Project or Software in the Public Interest, Inc. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for upstream attributions and ISO source-distribution compliance.

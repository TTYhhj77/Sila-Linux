# Sila Linux — Licensing, Trademarks, and Third-Party Notices

## 1. Project Licensing

- **Source Code, Build Scripts, Installer Configs, and System Configs** (`apps/`, `build/`, `calamares/`, `config/`):
  Licensed under the **GNU General Public License v3.0 or later (`GPL-3.0-or-later`)**.
  See [`LICENSE`](LICENSE) for the complete license text.
  This license ensures full compatibility with **PyQt6** (`GPL-3.0`), **Calamares** (`GPL-3.0-or-later`), **Debian `live-build`** (`GPL-3.0`), and **`grub-btrfs`** (`GPL-3.0`).

- **Original Artwork, Logos, Wallpapers, and Documentation** (`assets/`, `docs/`):
  Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`)** unless stated otherwise.
  See <https://creativecommons.org/licenses/by-sa/4.0/>.

## 2. Trademark Notices & Non-Affiliation

- **Debian™:** Sila Linux is an independent Linux distribution built on top of Debian 13 (`trixie`). Sila Linux is **not** officially endorsed by, sponsored by, or affiliated with the Debian Project or Software in the Public Interest, Inc. *Debian* is a registered trademark of Software in the Public Interest, Inc.
- **Linux®:** *Linux®* is the registered trademark of Linus Torvalds in the U.S. and other countries.
- **Firefox®:** *Firefox* is a registered trademark of the Mozilla Foundation. Sila Linux ships the unmodified `firefox-esr` package directly from official Debian repositories.
- **Other Trademarks:** KDE, Plasma, GNOME, XFCE, NVIDIA, AMD, Intel, Broadcom, Realtek, and Windows are trademarks of their respective owners and are used solely for descriptive and hardware-compatibility purposes.

## 3. Upstream Open-Source & Firmware Components

This repository does **not** redistribute compiled binaries of upstream software. During ISO generation (`build/build-iso.sh`), packages are fetched directly from their official upstream repositories under their respective licenses:

| Component | Upstream Source | License |
| :--- | :--- | :--- |
| Debian 13 (`trixie`) base & packages | <https://www.debian.org/> | DFSG-compliant licenses (GPL, LGPL, MIT, BSD, Apache-2.0, etc.) |
| Linux Kernel (`linux-image-amd64`) | <https://www.kernel.org/> (via Debian) | `GPL-2.0-only` |
| Liquorix Kernel (Zen-based) | <https://liquorix.net/> | `GPL-2.0-only` |
| KDE Plasma 6 | <https://kde.org/> | `GPL-2.0` / `GPL-3.0` / `LGPL-2.1` |
| Calamares Installer | <https://calamares.io/> | `GPL-3.0-or-later` |
| PyQt6 | <https://riverbankcomputing.com/> | `GPL-3.0-only` |
| `grub-btrfs` | <https://github.com/Antynea/grub-btrfs> | `GPL-3.0-only` |
| `fish` Shell | <https://fishshell.com/> | `GPL-2.0-only` |
| `fastfetch` | <https://github.com/fastfetch-cli/fastfetch> | `MIT` |
| `snapper` | <https://github.com/openSUSE/snapper> | `GPL-2.0-only` |
| Flatpak | <https://flatpak.org/> | `LGPL-2.1-or-later` |
| Firefox ESR | <https://www.mozilla.org/> (via Debian) | `MPL-2.0` |
| Google Noto & TLWG Thai Fonts | <https://fonts.google.com/noto> (via Debian) | `OFL-1.1` / `GPL-2.0` |
| Hardware Firmware (`non-free-firmware`) | Debian `non-free-firmware` archive | Redistributable vendor firmware licenses (see `/usr/share/doc/firmware-*/copyright` in installed system) |

## 4. Corresponding Source Compliance for Distributed ISO Images

When distributing prebuilt Sila Linux `.iso` images through external hosting or mirrors, corresponding source code for all GPL/LGPL/MPL components is available as follows:

1. **Sila Linux tools, build pipeline, and configurations:** This repository (<https://github.com/TTYhhj77/Sila-Linux>).
2. **Debian packages (unmodified binaries):** Official Debian 13 (`trixie`) `deb-src` archives at <https://deb.debian.org/debian> and <https://snapshot.debian.org/>.
3. **Liquorix Kernel packages:** Official Liquorix source repository at <https://liquorix.net/debian> and <https://github.com/damentz/liquorix-package>.
4. **`grub-btrfs`:** Upstream repository at <https://github.com/Antynea/grub-btrfs>.
5. **Per-package copyright notices:** Complete license texts for every installed package are preserved inside `/usr/share/doc/<package>/copyright` on every Sila Linux ISO and installation.

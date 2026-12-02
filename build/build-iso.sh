#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

# Sila Linux — Live ISO Build Entrypoint
# Run on a Debian amd64 host with root privileges:
#   sudo ./build/build-iso.sh

if [[ "${EUID}" -ne 0 ]]; then
    echo "Error: build-iso.sh must be run as root (use sudo)." >&2
    exit 1
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${REPO_ROOT}/build"
CHROOT_INC="${BUILD_DIR}/config/includes.chroot"
OUT_DIR="${BUILD_DIR}/out"

echo "[1/5] Staging Sila Linux assets, configs, Calamares, and apps..."
rm -rf "${CHROOT_INC}"
mkdir -p \
    "${CHROOT_INC}/etc/skel" \
    "${CHROOT_INC}/etc/systemd" \
    "${CHROOT_INC}/etc/sysctl.d" \
    "${CHROOT_INC}/etc/calamares" \
    "${CHROOT_INC}/usr/share/sila" \
    "${CHROOT_INC}/usr/share/applications" \
    "${CHROOT_INC}/usr/local/lib/sila-apps" \
    "${CHROOT_INC}/usr/bin"

# Copy branding, wallpapers, fastfetch configuration, and license notices
cp -r "${REPO_ROOT}/assets/branding" "${CHROOT_INC}/usr/share/sila/"
cp -r "${REPO_ROOT}/assets/wallpapers" "${CHROOT_INC}/usr/share/sila/"
cp -r "${REPO_ROOT}/assets/fastfetch" "${CHROOT_INC}/usr/share/sila/"
mkdir -p "${CHROOT_INC}/usr/share/doc/sila-linux"
cp "${REPO_ROOT}/LICENSE" "${REPO_ROOT}/THIRD_PARTY_NOTICES.md" "${CHROOT_INC}/usr/share/doc/sila-linux/"

# Copy user skeleton (fish, Konsole profile, Super+Space keyboard, autostart)
cp -a "${REPO_ROOT}/config/skel/." "${CHROOT_INC}/etc/skel/"

# Copy system smoothness and recovery policies
mkdir -p "${CHROOT_INC}/etc/systemd/system.conf.d"
cp "${REPO_ROOT}/config/system/zram-generator.conf" "${CHROOT_INC}/etc/systemd/zram-generator.conf"
cp "${REPO_ROOT}/config/system/90-sila-fast-shutdown.conf" "${CHROOT_INC}/etc/systemd/system.conf.d/90-sila-fast-shutdown.conf"
cp "${REPO_ROOT}/config/system/99-sila-desktop.conf" "${CHROOT_INC}/etc/sysctl.d/99-sila-desktop.conf"
cp "${REPO_ROOT}/config/system/snapper-root.conf" "${CHROOT_INC}/usr/share/sila/snapper-root.conf"

# Copy desktop entries
cp "${REPO_ROOT}/config/applications/"*.desktop "${CHROOT_INC}/usr/share/applications/"

# Copy Calamares installer configuration and branding
cp -a "${REPO_ROOT}/calamares/." "${CHROOT_INC}/etc/calamares/"

# Copy Sila Welcome Hub & Sila Driver Manager Python applications
mkdir -p "${CHROOT_INC}/usr/local/lib/sila-apps/apps"
cp "${REPO_ROOT}/apps/__init__.py" "${CHROOT_INC}/usr/local/lib/sila-apps/apps/"
cp -r "${REPO_ROOT}/apps/sila_common" "${CHROOT_INC}/usr/local/lib/sila-apps/apps/"
cp -r "${REPO_ROOT}/apps/sila_welcome" "${CHROOT_INC}/usr/local/lib/sila-apps/apps/"
cp -r "${REPO_ROOT}/apps/sila_driver_manager" "${CHROOT_INC}/usr/local/lib/sila-apps/apps/"

cat > "${CHROOT_INC}/usr/bin/sila-welcome" <<'EOF'
#!/usr/bin/env bash
# Skip autostart popup inside the Live USB session; always allow manual launch
if [[ "${1:-}" == "--autostart" ]]; then
    if [[ -d /run/live/medium ]]; then
        exit 0
    fi
    shift
fi
export PYTHONPATH="/usr/local/lib/sila-apps:${PYTHONPATH:-}"
exec python3 -m apps.sila_welcome.main "$@"
EOF

cat > "${CHROOT_INC}/usr/bin/sila-driver-manager" <<'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/local/lib/sila-apps:${PYTHONPATH:-}"
exec python3 -m apps.sila_driver_manager.main "$@"
EOF

chmod +x "${CHROOT_INC}/usr/bin/sila-welcome" "${CHROOT_INC}/usr/bin/sila-driver-manager"

echo "[2/5] Preparing live-build workspace..."
cd "${BUILD_DIR}"
lb clean --purge

echo "[3/5] Running lb config..."
lb config

echo "[4/5] Building ISO image (this may take 15-30 minutes)..."
lb build

echo "[5/5] Collecting build artifact..."
mkdir -p "${OUT_DIR}"
ISO_FILE="$(ls -1 "${BUILD_DIR}"/*.iso | head -n 1)"
mv "${ISO_FILE}" "${OUT_DIR}/sila-linux-amd64.iso"
sha256sum "${OUT_DIR}/sila-linux-amd64.iso" > "${OUT_DIR}/sila-linux-amd64.iso.sha256"

echo "Done: ${OUT_DIR}/sila-linux-amd64.iso"

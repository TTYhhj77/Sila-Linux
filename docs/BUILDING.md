# Building & Testing Sila Linux

This guide covers building the bootable `sila-linux-amd64.iso` image on a Debian Linux host and previewing the desktop applications locally.

## 1. Previewing the Desktop Apps (Windows or Linux)

Both `Sila Welcome Hub` and `Sila Driver Manager` include a safe dry-run (`--demo`) mode that simulates system actions without modifying your machine.

```bash
pip install -r apps/requirements.txt

# Launch Sila Welcome Hub in preview mode
python -m apps.sila_welcome.main --demo

# Launch Sila Driver Manager in preview mode
python -m apps.sila_driver_manager.main --demo
```

Run automated unit tests:

```bash
python -m pytest apps/tests -v
```

## 2. Building the Live ISO (Debian Linux Host)

Building a Debian `live-build` ISO requires a Linux environment (a Debian dual-boot install or Linux VM with at least **25 GB** free disk space and **4 GB+ RAM**).

### Install Build Dependencies

```bash
sudo apt update
sudo apt install -y live-build debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin mtools
```

### Build the ISO

From the repository root:

```bash
chmod +x build/build-iso.sh build/auto/config build/config/hooks/live/*.hook.chroot
sudo ./build/build-iso.sh
```

When complete, the output image is written to `build/out/sila-linux-amd64.iso`.

## 3. Testing in a Virtual Machine (QEMU / VirtualBox)

Before flashing to USB for dual-boot installation, test UEFI boot and Calamares partitioning inside QEMU:

```bash
qemu-system-x86_64 \
  -enable-kvm \
  -m 4096 \
  -smp 4 \
  -bios /usr/share/ovmf/OVMF.fd \
  -cdrom build/out/sila-linux-amd64.iso \
  -boot d \
  -vga virtio \
  -display sdl,gl=on
```

### Verification Checklist

- [ ] Live ISO boots cleanly into KDE Plasma 6 with the Sila Slate dark wallpaper.
- [ ] Opening Konsole starts `fish` and displays the `fastfetch` Sila Linux mark.
- [ ] `Install Sila Linux` launches Calamares with English, Thai, and international languages.
- [ ] Both **Debian Standard** and **Liquorix** kernels appear offline with plain-language descriptions.
- [ ] Automatic partitioning uses Btrfs (`@` and `@home`), and `Install alongside` detects Windows partitions for dual-boot.
- [ ] After installation, `Sila Welcome Hub` launches on first login and `Super + Space` switches keyboard layouts.
- [ ] Running an `apt` install creates a quiet Btrfs snapshot visible in `sudo snapper list` and GRUB.

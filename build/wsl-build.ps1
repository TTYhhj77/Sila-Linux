<#
.SYNOPSIS
    Builds sila-linux-amd64.iso using WSL2 Debian and copies the ISO back to Windows.
.USAGE
    .\build\wsl-build.ps1
#>

$ErrorActionPreference = "Stop"

$RepoWin = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$OutWin  = Join-Path $RepoWin "build\out"

Write-Host "[1/4] Checking WSL2 Debian..." -ForegroundColor Cyan
$wslList = (wsl --list --quiet 2>&1) -join "`n"
if ($LASTEXITCODE -ne 0 -or $wslList -notmatch "Debian") {
    Write-Error "WSL Debian is not installed yet. Run 'wsl --install -d Debian' in an Administrator PowerShell, reboot, set up your Debian username/password, and re-run this script."
    exit 1
}

# Convert Windows path (e.g. C:\Users\Admin\Linux os) to WSL path (/mnt/c/Users/Admin/Linux os)
$drive = $RepoWin.Substring(0, 1).ToLower()
$rest  = $RepoWin.Substring(2).Replace("\", "/")
$RepoWsl = "/mnt/$drive$rest"

Write-Host "[2/4] Installing build dependencies inside WSL Debian (you may be prompted for your Debian sudo password)..." -ForegroundColor Cyan
wsl -d Debian -- bash -lc "sudo apt-get update && sudo apt-get install -y live-build debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin mtools rsync"

Write-Host "[3/4] Syncing project to native Linux ext4 (~/sila-linux) and building ISO..." -ForegroundColor Cyan
$buildCmd = @"
set -euo pipefail
mkdir -p ~/sila-linux
rsync -a --delete --exclude='.venv' --exclude='.pytest_cache' --exclude='__pycache__' --exclude='build/out' --exclude='build/chroot' --exclude='build/binary' --exclude='build/cache' --exclude='build/.build' '$RepoWsl/' ~/sila-linux/
cd ~/sila-linux
chmod +x build/build-iso.sh build/auto/config build/config/hooks/live/*.hook.chroot
sudo ./build/build-iso.sh
"@
wsl -d Debian -- bash -lc $buildCmd

Write-Host "[4/4] Copying finished ISO back to $OutWin..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $OutWin | Out-Null
wsl -d Debian -- bash -lc "cp -f ~/sila-linux/build/out/sila-linux-amd64.iso* '$RepoWsl/build/out/'"

Write-Host "Build complete! ISO saved to: $OutWin\sila-linux-amd64.iso" -ForegroundColor Green

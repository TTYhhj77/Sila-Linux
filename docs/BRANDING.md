# Sila Linux — Visual Identity & Branding

**Sila** (ศิลา) means *stone* or *bedrock*. The visual system reflects stability, clarity, and restraint.

## Logo

The primary mark consists of two chamfered geometric slabs joined by a diagonal keystone, forming an abstract **S** monolith.

- **Primary (Light background):** [`assets/branding/sila-logo.svg`](../assets/branding/sila-logo.svg)
- **Dark background variant:** [`assets/branding/sila-logo-dark-bg.svg`](../assets/branding/sila-logo-dark-bg.svg)
- **Monochrome mark (panels, boot splash, icons):** [`assets/branding/sila-mark-mono.svg`](../assets/branding/sila-mark-mono.svg)

### Guidelines

- Keep the mark on its 256×256 grid proportions; do not stretch or add drop shadows or glow effects.
- Maintain at least `32px` (or 12.5% of mark width) clear space around the logo.
- Use `sila-mark-mono.svg` for sizes below `24px`.

## Color Palette

| Role | Name | Hex (Light UI) | Hex (Dark UI) |
| :--- | :--- | :--- | :--- |
| Primary Stone | Slate Mid | `#333C47` | `#E5E9F0` |
| Deep Stone | Slate Dark | `#1E242B` | `#9AA5B4` |
| Accent | Mineral Teal | `#2E8B8B` | `#3EA3A3` |
| Canvas | Background | `#F2F4F7` | `#12161B` |

## Wallpapers

Wallpapers are authored as resolution-independent `3840×2160` vector SVGs using low-contrast architectural strata so desktop icons and window titles remain easy to read:

- **Dark (Default):** [`assets/wallpapers/sila-slate-dark.svg`](../assets/wallpapers/sila-slate-dark.svg)
- **Light:** [`assets/wallpapers/sila-slate-light.svg`](../assets/wallpapers/sila-slate-light.svg)

To rasterize 4K PNGs for display managers or Plymouth if needed:

```bash
rsvg-convert -w 3840 -h 2160 assets/wallpapers/sila-slate-dark.svg -o sila-slate-dark.png
```

## Terminal Branding (`fastfetch`)

- ASCII logo: [`assets/fastfetch/sila-ascii.txt`](../assets/fastfetch/sila-ascii.txt)
- Config: [`assets/fastfetch/config.jsonc`](../assets/fastfetch/config.jsonc)

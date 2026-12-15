<div align="center">
  <img src="assets/logo.svg" alt="LayerFetch" width="480"/>

  **Your wallpaper. Your terminal. In sync.**

  ![Windows](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows)
  ![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python)
  ![License](https://img.shields.io/badge/license-MIT-72e2d1)
  ![CI](https://github.com/1nunt/LayerFetch/actions/workflows/tests.yml/badge.svg)

  **English** · [Português brasileiro](README.pt-BR.md)
</div>

---

> [!IMPORTANT]
> **Layer is mandatory.** LayerFetch is a companion for the separate Layer wallpaper
> application. It does **not** include Layer and intentionally does not support
> Windows wallpaper fallback. Layer must be running and must provide
> `%LOCALAPPDATA%\WiredWalls\current.bmp`.

## Why LayerFetch?

LayerFetch connects the image currently selected in **Layer** to a live
**WezTerm** + **Fastfetch** experience. A color-matched HD portrait and
system information refresh when Layer changes the wallpaper, without
restarting your interactive CMD or PowerShell session.

- **Live wallpaper detection** using Layer's `current.bmp`.
- **YuNet human face detection**, with an **anime LBP face detector** fallback.
- **384 × 384 PNG portraits**, configurable resolution; no blocky ASCII art.
- **Random high-detail crops** when no face is found.
- **6-cluster palette extraction** to recolor WezTerm and Fastfetch.
- **Independent top status pane**: preserves your shell history and typed commands.
- **PowerShell or CMD** via a single WezTerm configuration.
- **Portable paths**, editable JSON configuration, isolated app data.
- **Verified downloads** of optional runtime components and models.

## Requirements

- Windows 10/11, 64-bit.
- **Layer** installed and running with a wallpaper selected.
- Internet access during installation.
- PowerShell 5.1 or newer.
- Python 3.11+ (the installer attempts a signed official Python 3.12 download
  when Python is absent).
- No Microsoft Store or Winget required.

## Install

Clone or download this repository to a location of your choice. In PowerShell:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:LOCALAPPDATA\LayerFetch\launch.ps1"
```

Open **LayerFetch - PowerShell** or **LayerFetch - CMD** from the desktop. Keep the project folder in place. Each shortcut starts a new window with the live panel.

Installation is **user-local**. Dependencies are installed in
`%LOCALAPPDATA%\LayerFetch`. Your original WallFetch and Layer installations
are left untouched. Windows may prompt about launching scripts depending on
your security configuration. Read the script before running it.

### Manual run

After installation, from the repository root:

```powershell
& "$env:LOCALAPPDATA\LayerFetch\.venv\Scripts\python.exe" -m src.main --once
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:LOCALAPPDATA\LayerFetch\launch.ps1"
```

## Customization

Copying `config/settings.example.json` into
`%LOCALAPPDATA%\LayerFetch\config.json` is handled on first install.

| Key | Default | Purpose |
| --- | --- | --- |
| `portrait_size` | `384` | Actual PNG crop dimensions |
| `detector_max_side` | `1024` | Maximum detection input dimension |
| `face_threshold` | `0.72` | Human detector confidence |
| `face_padding` | `1.19` | Face framing multiplier |
| `interval_seconds` | `0.6` | Wallpaper polling frequency |
| `random_patches` | `6` | Detail crops considered |
| `accent_brightness` | `240` | Adaptive accent brightness |
| `shell` | `powershell` | `powershell` or `cmd` |
| `panel_rows` | `15` | Preferred panel height |

The original design renders the image in WezTerm's background layer as a real
PNG. Fastfetch outputs textual metadata into the separate panel; it is *not*
used to draw the portrait with half-block or ASCII characters.

## How it works

```text
Layer (required) → current.bmp → change monitor
                        ↓
                  OpenCV / YuNet
                  anime LBP fallback
                        ↓
                  face or detail crop
                        ↓
                 384px PNG + palette
                        ↓
             WezTerm status + Fastfetch pane
               (interactive shell stays alive)
```

The wallpaper and all generated images remain **on your own device**, under
`%LOCALAPPDATA%\LayerFetch`. No photo is sent to a LayerFetch server.

## Troubleshooting

- **“Layer is required”** — start Layer and select a wallpaper; verify that
  `%LOCALAPPDATA%\WiredWalls\current.bmp` exists.
- **No panel or portrait** — run `python -m src.main --once` with the installed
  virtualenv Python and check the reported error.
- **Install download rejected** — an official download did not match its pinned
  SHA-256 or release checksum; do not bypass this check.
- **CMD instead of PowerShell** — change `shell` in `config.json` and relaunch.
- **Old wallpaper visible** — check that Layer is updating `current.bmp` and
  that WezTerm can read the generated `theme.json`.
- **Cannot launch .ps1** — invoke it with
  `powershell.exe -NoProfile -ExecutionPolicy Bypass -File <script>`.

## Uninstall

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1
```

Add `-KeepConfig` to preserve your preferences. This removes only
LayerFetch runtime data; it never removes **Layer** or **WallFetch**.

## Development

```powershell
python -m unittest discover -s tests -v
```

GitHub Actions runs the unit tests on Windows with Python 3.11, 3.12 and 3.13.
This repository intentionally excludes private screenshots, wallpapers,
local cache and third-party executable distributions. Sanitized real
screenshots and a demonstration GIF are planned after end-to-end visual
validation; none are falsely presented as real here.

## License & credits

LayerFetch source: **MIT** (see [LICENSE](LICENSE)). Built with
[Fastfetch](https://github.com/fastfetch-cli/fastfetch),
[WezTerm](https://github.com/wezterm/wezterm),
[OpenCV](https://github.com/opencv/opencv),
[YuNet](https://github.com/opencv/opencv_zoo) and
[nagadomi's anime face detector](https://github.com/nagadomi/lbpcascade_animeface).
See [third-party notices](THIRD_PARTY_NOTICES.md) for license details.
Layer is an independent required application, not part of this repository.

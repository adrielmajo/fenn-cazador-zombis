# 👻 Idle App Hunter: a Fenn plugin

Finds the apps you haven't used for hours that are still eating your RAM, and closes them with two clicks.

*[Leer en español](README.es.md)*

Plugin for the [Fenn](https://fenn.click) notch (Windows). Plugin id: `vd-zombis`.

## What it does

The plugin notes every second which app you're using. A **zombie** is an app you haven't brought to
the front for more than 1 hour (configurable) but that still uses **more than 150 MB of RAM** or CPU.
For example: Discord in the tray, a forgotten editor or a second browser.

- The tile says how many zombies there are and how much RAM they hold "trapped".
- The page lists them with their RAM, CPU use and how long they've been unused.
- **Click one twice** to close it. It first asks nicely (the same message as the window's ✕), so if there's
  unsaved work **the app asks you**. It only forces the close when no window is left (tray apps).
- **"Close all"**, also with confirmation.
- **"Click: ignore"** mode so an app never shows up again.

## Details

- It never touches system, antivirus or driver processes, Fenn, terminals or code editors
  (`PROTECTED` list in `main.py`), nor other users' processes.
- Every close is logged in `cerrados.log` in the plugin's data folder.
- Unused time starts counting when you install the plugin.

## Language

The interface is in **English** and **Spanish**. It follows your Windows display language
(Spanish if Windows is in Spanish, English otherwise), and you can switch it any time with the
**English / Español** chips at the bottom of the plugin's page.

## Requirements

- Windows 10 or 11 with [Fenn](https://fenn.click) 0.6 or later.
- [Python 3.8+](https://www.python.org/downloads/windows/) available as `python` on the PATH.
- `psutil` (required).

## Install

**From Fenn (recommended)**

1. In Fenn, open **Plugins** and choose to install from a GitHub link.
2. Paste this repository's address: `https://github.com/adrielmajo/fenn-cazador-zombis`.
3. Accept the notice: plugins run with your permissions, like any program.
4. Install the dependency: `python -m pip install psutil`

**By hand**

1. Download the ZIP of the latest version (**Releases**) or click **Code → Download ZIP**.
2. Copy the folder to `%APPDATA%\Fenn\plugins\vd-zombis` (the folder must be named `vd-zombis`).
3. Fenn picks it up within a few seconds. If not, restart Fenn.
4. Install the dependency: `python -m pip install psutil`

To uninstall, delete `%APPDATA%\Fenn\plugins\vd-zombis` and its data in `%APPDATA%\Fenn\plugin-data\vd-zombis`.

## Files

| File | What for |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | This document in Spanish |
| `README.md` | This document |
| `THIRD-PARTY-NOTICES.txt` | MIT license of the `fenn.py` SDK |
| `fenn.py` | Fenn's Python plugin SDK (MIT) |
| `i18n.py` | English / Spanish interface texts |
| `main.py` | The plugin (logic and notch views) |
| `plugin.toml` | Manifest Fenn reads (name, icon, command, size) |
| `requirements.txt` | Python dependencies |
| `win.py` | Windows helpers with ctypes (windows, idle time, clipboard, Recycle Bin) |

## Privacy

Everything stays on your PC. No network connections.

## License

Code under **GNU GPL v3.0** (see [LICENSE](LICENSE)). `fenn.py` is Fenn's plugin SDK,
distributed under the MIT license (see [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Unofficial plugin: not affiliated with Fenn or its authors.

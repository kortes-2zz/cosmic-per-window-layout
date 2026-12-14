[English](README.md) | **[Русский](README.ru.md)**

# COSMIC Per-Window Keyboard Layout Switcher

A lightweight background daemon for **COSMIC Desktop (Pop!_OS 24.04)** that remembers and switches keyboard layouts independently for each application window.

## How It Works
1. Captures `Ctrl + Shift` keystrokes at the input device level using `evdev`.
2. Tracks window focus events via the `zcosmic_toplevel_info_v1` Wayland protocol (`pywayland`).
3. Stores the active layout (`us` / `ru`) per window ID and updates `~/.config/cosmic/com.system76.CosmicComp/v1/xkb_config` on focus change, keeping the native COSMIC panel indicator in sync.

## Installation (Pop!_OS 24.04)

Clone the repository using the clone URL from the Code button above, then run the installer:

```bash
cd cosmic-per-window-layout
./install.sh
```

After installation, **reboot your system** (or log out and log back in) so that the `input` group permissions take effect.

## Service Management
* Check status: `systemctl --user status cosmic-per-window-layout.service`
* Stop service: `systemctl --user stop cosmic-per-window-layout.service`
* Disable autostart: `systemctl --user disable cosmic-per-window-layout.service`

## License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

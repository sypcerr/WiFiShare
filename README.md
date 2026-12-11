# WiFiShare

Native GTK 4 / libadwaita hotspot manager for Linux with device management, password controls and manual NoSleep.

Version **1.0.0 (release candidate)**.

## Features

- Runtime detection of AP-capable Wi-Fi adapters and NetworkManager profiles.
- Creates a protected hotspot on demand; configurable SSID, 2.4/5 GHz and automatic channel.
- Connected clients, signal, traffic, aliases and disconnect action.
- Password management via D-Bus; changes apply at next hotspot start.
- Nine languages and light/dark/system appearance.
- NoSleep using a persistent user service.

## Requirements

Python 3, PyGObject, GTK 4, libadwaita 1.5+, python-dbus, NetworkManager, systemd/logind, iw, iproute2 and an AP-capable adapter. Polkit/pkexec may be required to disconnect clients. A separate uplink is recommended.

| Target distro | Dependencies |
|---|---|
| Arch / CachyOS / EndeavourOS | `sudo pacman -S python python-gobject python-dbus gtk4 libadwaita networkmanager iw iproute2 polkit` |
| Fedora | `sudo dnf install python3 python3-gobject python3-dbus gtk4 libadwaita NetworkManager iw iproute polkit` |
| Ubuntu 24.04+ / Debian 13+ / Mint 22+ | `sudo apt install python3 python3-gi python3-dbus gir1.2-gtk-4.0 gir1.2-adw-1 network-manager iw iproute2 policykit-1` |
| openSUSE Tumbleweed | `sudo zypper install python3-gobject python3-dbus typelib-1_0-Gtk-4_0 typelib-1_0-Adw-1 NetworkManager iw iproute2 polkit` |

Target distributions are not certified. Do not switch a working network backend blindly. Check the installed libadwaita version.

## Install

From this repository directory run `./install.sh`. No sudo needed once dependencies are installed. Or run `/usr/bin/python3 src/wifishare.py`.

## Packaging

Native source installation is recommended. `packaging/build-appimage.sh` builds an experimental host-dependent AppImage; it does not bundle GTK/Python, so host dependencies are still required. A self-contained AppImage requires an older compatible build base and integration testing.

## Security and limitations

Passwords go through NetworkManager D-Bus, never via command-line arguments. Local settings are outside this repository. Driver support, authorization and activation latency vary. Device disconnect is not a permanent ban. NoSleep survives app closure but not reboot; it does not override forced shutdown. No firewall or regulatory restrictions are bypassed.

## Testing

`/usr/bin/python3 -m unittest discover -s tests -v`. Tested on CachyOS; other distributions require integration testing.

Maintainer: [sypcerr](https://github.com/sypcerr). See LICENSE.


Uninstall: run ./uninstall.sh; existing NetworkManager profiles and user preferences are retained.

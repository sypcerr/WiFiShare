# WiFiShare

**Turn your Linux PC into a Wi-Fi hotspot — with a native desktop app.**

Share your internet connection, manage connected devices and keep your PC awake.

[Download WiFiShare](https://github.com/sypcerr/wifishare/releases/latest) · [Report a problem](https://github.com/sypcerr/wifishare/issues)

## Quick start

### 1. Download WiFiShare

Open [Releases](https://github.com/sypcerr/wifishare/releases/latest) and download the latest `x86_64.AppImage` file (for most Intel/AMD PCs).

### 2. Install system dependencies if needed

The AppImage contains WiFiShare itself. It uses Python, GTK and the networking services installed on your Linux system. You do **not** need appimagetool to run it.

If the app does not start, open a terminal and use the command for your distribution:

| Linux distribution | Command |
|---|---|
| Arch, CachyOS, EndeavourOS | `sudo pacman -S python python-gobject python-dbus gtk4 libadwaita networkmanager iw iproute2 polkit` |
| Fedora | `sudo dnf install python3 python3-gobject python3-dbus gtk4 libadwaita NetworkManager iw iproute polkit` |
| Ubuntu 24.04+, Debian 13+, Linux Mint 22+ | `sudo apt install python3 python3-gi python3-dbus gir1.2-gtk-4.0 gir1.2-adw-1 network-manager iw iproute2 policykit-1` |
| openSUSE Tumbleweed | `sudo zypper install python3-gobject python3-dbus typelib-1_0-Gtk-4_0 typelib-1_0-Adw-1 NetworkManager iw iproute2 polkit` |

NetworkManager must already be your active network backend. Do not change a working network setup just to install WiFiShare. The app requires libadwaita 1.5+ and systemd/logind.

### 3. Open WiFiShare

Right-click the downloaded AppImage, open **Properties → Permissions**, allow it to run as a program and double-click it.

Alternatively, from the folder containing the download:

```bash
chmod +x WiFiShare-1.0.0-host-dependent-x86_64.AppImage
./WiFiShare-1.0.0-host-dependent-x86_64.AppImage
```

If you receive a FUSE error, try:

```bash
./WiFiShare-1.0.0-host-dependent-x86_64.AppImage --appimage-extract-and-run
```

### 4. Share your connection

1. Connect your PC to the internet, preferably via Ethernet or a separate Wi-Fi adapter.
2. Open WiFiShare and turn on the hotspot. A compatible, idle Wi-Fi adapter is needed.
3. Open the password manager to reveal the generated password or set your own.
4. On your phone or tablet, connect to the WiFiShare network.
5. Use Settings to change the network name (SSID), frequency band, language or theme.

The hotspot name, password and frequency changes take effect at the next hotspot start.

## Features

- Start and stop a password-protected Wi-Fi hotspot.
- Choose 2.4 GHz or 5 GHz, depending on your adapter.
- View connected devices, signal, IP/MAC addresses and traffic counters.
- Rename devices locally and request disconnection.
- Prevent automatic sleep using NoSleep, even when the app is closed.
- Choose from nine languages and light, dark or system appearance.

## Linux compatibility

CachyOS has been tested locally. Arch, EndeavourOS, Ubuntu 24.04+, Debian 13+, Linux Mint 22+, Fedora and openSUSE Tumbleweed are target platforms; full integration testing on these systems is still pending. Other distributions with the required packages may also work.

Your wireless adapter must support access-point (AP) mode. Some drivers do not expose connected-device statistics. A device can reconnect after disconnection if it knows the password. NoSleep does not override forced shutdown.

## Install into your application menu (optional)

Download the source archive from Releases and extract it. Open a terminal inside the extracted folder and run:

```bash
./install.sh
```

WiFiShare will appear in your application menu. To uninstall, run `./uninstall.sh` from the same folder. Your existing NetworkManager profiles and local preferences are retained.

## For developers

WiFiShare is written in Python with GTK 4/libadwaita. It uses NetworkManager D-Bus for password operations and nmcli for profile management. The experimental AppImage contains application code, not a bundled Python/GTK runtime. To rebuild it, use `packaging/build-appimage.sh` with appimagetool available on your PATH.

```bash
/usr/bin/python3 -m unittest discover -s tests -v
/usr/bin/python3 -m py_compile src/*.py
```

Passwords are passed through D-Bus rather than command-line arguments; local settings are stored outside the repository. No firewall or regulatory restrictions are bypassed.

## License

MIT — see [LICENSE](LICENSE). Maintainer: [sypcerr](https://github.com/sypcerr).

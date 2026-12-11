#!/bin/sh
set -eu
cd "$(dirname "$0")"
/usr/bin/python3 -c 'import gi,dbus; gi.require_version("Gtk","4.0"); gi.require_version("Adw","1"); from gi.repository import Adw; assert (Adw.get_major_version(),Adw.get_minor_version()) >= (1,5), "libadwaita 1.5+ required"'
for tool in nmcli iw ip systemctl; do command -v "$tool" >/dev/null || { echo "Missing dependency: $tool" >&2; exit 1; }; done
data=$(printenv XDG_DATA_HOME || true)
[ -n "$data" ] || data="$HOME/.local/share"
dest="$data/wifishare"
mkdir -p "$dest" "$data/applications" "$data/icons/hicolor/scalable/apps"
install -m 644 src/*.py "$dest/"
install -m 644 packaging/io.sypcer.WiFiShare.svg "$data/icons/hicolor/scalable/apps/io.sypcer.WiFiShare.svg"
printf '[Desktop Entry]\nType=Application\nName=WiFiShare\nComment=Manage your Wi-Fi hotspot\nExec=/usr/bin/python3 "%s/wifishare.py"\nIcon=network-wireless\nTerminal=false\nCategories=Network;\nStartupNotify=true\n' "$dest" > "$data/applications/io.sypcer.WiFiShare.desktop"
if command -v update-desktop-database >/dev/null; then update-desktop-database "$data/applications"; fi
echo 'WiFiShare installed for current user.'

#!/bin/sh
set -eu
data=$(printenv XDG_DATA_HOME || true)
[ -n "$data" ] || data="$HOME/.local/share"
config=$(printenv XDG_CONFIG_HOME || true)
[ -n "$config" ] || config="$HOME/.config"
systemctl --user stop wifishare-nosleep.service 2>/dev/null || true
rm -f "$config/systemd/user/wifishare-nosleep.service"
systemctl --user daemon-reload
rm -f "$data/wifishare/wifishare.py" "$data/wifishare/backend.py" "$data/wifishare/nosleep.py" "$data/applications/io.sypcer.WiFiShare.desktop" "$data/icons/hicolor/scalable/apps/io.sypcer.WiFiShare.svg"
echo 'Application removed. NetworkManager profiles and local settings were retained.'

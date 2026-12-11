#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tool=$(command -v appimagetool || true)
[ -n "$tool" ] || { echo 'Install appimagetool from https://github.com/AppImage/appimagetool/releases first.' >&2; exit 1; }
arch=$(uname -m)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT HUP INT TERM
app="$work/WiFiShare.AppDir"
mkdir -p "$app/usr/share/wifishare" dist
cp src/*.py "$app/usr/share/wifishare/"
cp packaging/io.sypcer.WiFiShare.svg "$app/"
cat > "$app/io.sypcer.WiFiShare.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=WiFiShare
Exec=AppRun
Icon=io.sypcer.WiFiShare
Terminal=false
Categories=Network;
DESKTOP
cat > "$app/AppRun" <<'RUN'
#!/bin/sh
set -eu
here=$(dirname "$(readlink -f "$0")")
exec /usr/bin/python3 "$here/usr/share/wifishare/wifishare.py" "$@"
RUN
chmod +x "$app/AppRun"
ARCH="$arch" "$tool" "$app" "dist/WiFiShare-1.0.0-host-dependent-$arch.AppImage"

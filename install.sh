#!/bin/sh
# Installs Artery for this user.
#   ./install.sh              build, then add the program and its app menu entry
#   ./install.sh --default    also make it the file manager ("open folder", and Super+E in blood-dotfiles)
#   ./install.sh --undefault  give that back to what you had before
#   ./install.sh --desktop    also handle portal dialogs and Show in folder
#   ./install.sh --no-desktop restore the previous portal and D-Bus settings
set -eu
here=$(cd "$(dirname "$0")" && pwd)
settings="$HOME/.config/rice/settings.json"
# What opened folders before --default, so that --undefault can give it back.
previous="${XDG_STATE_HOME:-$HOME/.local/state}/artery/previous"

# The "files" entry of the settings file of hyprland-rice and blood-dotfiles, if there is one.
read_setting() {
    [ -f "$settings" ] && python3 -I - "$settings" <<'PY' || true
import json, sys
print(json.load(open(sys.argv[1])).get("files", ""))
PY
}

use_files() { # setting, desktop entry
    if [ -f "$settings" ] && [ -n "$1" ]; then
        python3 -I - "$settings" "$1" <<'PY'
import json, sys
path, name = sys.argv[1], sys.argv[2]
data = json.load(open(path))
data["files"] = name
json.dump(data, open(path, "w"), indent=4)
PY
    fi
    [ -z "$2" ] || xdg-mime default "$2" inode/directory
    command -v hyprctl >/dev/null && hyprctl reload >/dev/null 2>&1 || true
}

reload_desktop() {
    systemctl --user daemon-reload
    dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ReloadConfig >/dev/null
    systemctl --user restart xdg-desktop-portal.service
}

if [ "${1:-}" = --no-desktop ]; then
    systemctl --user stop artery-manager.service artery-portal.service 2>/dev/null || true
    /usr/bin/python3 "$here/tools/desktop-config.py" restore
    reload_desktop
    exit 0
fi

if [ "${1:-}" = --undefault ]; then
    if [ ! -f "$previous" ]; then
        echo "Nothing to give back: --default was not used."
        exit 0
    fi
    use_files "$(sed -n 1p "$previous")" "$(sed -n 2p "$previous")"
    rm "$previous"
    echo "The previous file manager is back."
    exit 0
fi

"$here/build.sh"
bin="$HOME/.local/bin"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/scalable/apps"
lib="$HOME/.local/lib/artery"
mkdir -p "$bin" "$lib" "$apps" "$icons"
# Replacing by rename works while an old window is still open.
cp "$here/build/artery" "$lib/artery.new"
mv "$lib/artery.new" "$lib/artery"
# A small launcher turns off the MangoHud overlay, however the program is started.
cat > "$bin/artery.new" <<LAUNCH
#!/bin/sh
DISABLE_MANGOHUD=1 exec "$lib/artery" "\$@"
LAUNCH
chmod +x "$bin/artery.new"
mv "$bin/artery.new" "$bin/artery"
cp "$here/data/artery.svg" "$icons/artery.svg"
cat > "$apps/artery.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Artery
Comment=File explorer
Exec=$bin/artery %f
Icon=artery
Terminal=false
Categories=System;FileManager;
MimeType=inode/directory;
DESKTOP
command -v update-desktop-database >/dev/null && update-desktop-database "$apps" || true

if [ "${1:-}" = --desktop ]; then
    install -m 644 "$here/tools/desktop.py" "$here/tools/desktop-config.py" "$lib"
    /usr/bin/python3 "$lib/desktop-config.py" install
    reload_desktop
    echo "Artery now handles portal dialogs and Show in folder. Undo with: $here/install.sh --no-desktop"
elif [ "${1:-}" = --default ]; then
    # The full path: Hyprland does not search ~/.local/bin, and the shell's menus run this
    # setting as one program name.
    if [ ! -f "$previous" ]; then
        mkdir -p "$(dirname "$previous")"
        { read_setting; xdg-mime query default inode/directory; } >"$previous"
    fi
    use_files "$bin/artery" artery.desktop
    echo "Artery is now the file manager. Undo with: $here/install.sh --undefault"
else
    echo "Installed. Make it the file manager with: $here/install.sh --default"
fi

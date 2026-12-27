#!/usr/bin/python3
"""Install or restore the current user's Artery desktop integration."""
from configparser import ConfigParser
from io import StringIO
import os
from pathlib import Path
import shutil
import sys

home = Path.home()
data = Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share")
config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
state = Path(os.environ.get("XDG_STATE_HOME") or home / ".local/state") / "artery/desktop"
lib = home / ".local/lib/artery"
system = Path("/usr/share/xdg-desktop-portal")
services = data / "dbus-1/services"
backend = "org.freedesktop.impl.portal.desktop.artery"
manager = "org.freedesktop.FileManager1"
marker = data / "artery/picker-v1"
dropin = config / "systemd/user/xdg-desktop-portal.service.d/artery.conf"
chooser_key = "org.freedesktop.impl.portal.FileChooser"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".artery-new")
    temp.write_text(text)
    temp.replace(path)


def backup(path):
    saved = state / "backup" / path.relative_to("/")
    absent = saved.with_name(saved.name + ".absent")
    if not saved.exists() and not absent.exists():
        saved.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            shutil.copy2(path, saved)
        else:
            absent.touch()


def refresh():
    dest = lib / "portals"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.portal"):
        if old.is_symlink() and not old.exists():
            old.unlink()
    for entry in (system / "portals").glob("*.portal"):
        link = dest / entry.name
        if not link.is_symlink() and not link.exists():
            link.symlink_to(entry)
    write(dest / "artery.portal", f"[portal]\nDBusName={backend}\nInterfaces={chooser_key};\n")


def restore():
    saved = state / "backup"
    for backup_file in saved.rglob("*"):
        if not backup_file.is_file():
            continue
        path = Path("/") / backup_file.relative_to(saved)
        if path.name.endswith(".absent"):
            path.with_suffix("").unlink(missing_ok=True)
        else:
            write(path, backup_file.read_text())
    if state.exists():
        shutil.rmtree(state)


def install():
    from gi.repository import Gio
    Gio.bus_get_sync(Gio.BusType.SESSION)

    desktop = (os.environ.get("XDG_CURRENT_DESKTOP") or "").split(":")[0].lower()
    if not desktop or "/" in desktop:
        raise SystemExit("Run --desktop from your graphical desktop session")
    base = config / "xdg-desktop-portal"
    preference = base / f"{desktop}-portals.conf"
    ini = ConfigParser(interpolation=None)
    ini.optionxform = str
    sources = (preference, base / "portals.conf", system / preference.name, system / "portals.conf")
    for candidate in sources:
        if candidate.is_file():
            ini.read(candidate)
            break
    if not ini.has_section("preferred"):
        ini.add_section("preferred")
    ini["preferred"].setdefault("default", "gtk")
    ini["preferred"][chooser_key] = "artery;gtk"
    rendered = StringIO()
    ini.write(rendered, space_around_delimiters=False)

    # Keep the distribution's other desktop backends visible to the portal.
    dropin_text = (
        f'[Service]\nEnvironment="XDG_DESKTOP_PORTAL_DIR={lib / "portals"}"\n'
        f'ExecStartPre=/usr/bin/python3 "{lib / "desktop-config.py"}" refresh\n'
    )
    files = {dropin: dropin_text, marker: ""}
    for name, mode in ((backend, "portal"), (manager, "manager")):
        command = f'/usr/bin/python3 "{lib / "desktop.py"}" {mode}'
        unit = f"artery-{mode}.service"
        files[services / f"{name}.service"] = (
            f"[D-BUS Service]\nName={name}\nExec={command}\nSystemdService={unit}\n"
        )
        files[config / "systemd/user" / unit] = (
            f"[Service]\nType=dbus\nBusName={name}\nExecStart={command}\n"
        )
    for path in files:
        backup(path)
    for path, contents in files.items():
        write(path, contents)
    # The portal reads its preferences from the override directory as well.
    dest = lib / "portals"
    write(dest / preference.name, rendered.getvalue())


if __name__ == "__main__":
    {"install": install, "restore": restore, "refresh": refresh}[sys.argv[1]]()

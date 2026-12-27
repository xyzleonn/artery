#!/usr/bin/python3
"""D-Bus bridge for the Artery picker and file manager."""
import json
import os
from pathlib import Path
import sys

from gi.repository import Gio, GLib

DESKTOP = "org.freedesktop.portal.Desktop"
BACKEND = "org.freedesktop.impl.portal.desktop.artery"
GTK = "org.freedesktop.impl.portal.desktop.gtk"
CHOOSER = "org.freedesktop.impl.portal.FileChooser"
REQUEST = "org.freedesktop.impl.portal.Request"
MANAGER = "org.freedesktop.FileManager1"
DESKTOP_PATH = "/org/freedesktop/portal/desktop"
MANAGER_PATH = "/org/freedesktop/FileManager1"
ARTERY = str(Path.home() / ".local/bin/artery")


def interface(name, methods):
    xml = [f'<node><interface name="{name}">']
    for method, incoming, outgoing in methods:
        xml.append(f'<method name="{method}">')
        for direction, types in (("in", incoming), ("out", outgoing)):
            xml.extend(f'<arg type="{t}" direction="{direction}"/>' for t in types)
        xml.append("</method>")
    xml.append("</interface></node>")
    return Gio.DBusNodeInfo.new_for_xml("".join(xml)).interfaces[0]


CHOOSER_INFO = interface(
    CHOOSER, [(method, ("o", "s", "s", "s", "a{sv}"), ("u", "a{sv}"))
              for method in ("OpenFile", "SaveFile", "SaveFiles")]
)
REQUEST_INFO = interface(REQUEST, [("Close", (), ())])
MANAGER_INFO = interface(
    MANAGER, [(method, ("as", "s"), ())
              for method in ("ShowFolders", "ShowItems", "ShowItemProperties")]
)


def local_path(uri):
    if not uri.startswith("file:"):
        return None
    try:
        path, host = GLib.filename_from_uri(uri)
        return path if host in (None, "", "localhost") else None
    except GLib.Error:
        return None


def picker_args(method, title, opts):
    save = method == "SaveFile"
    folder = opts.get("directory", False)
    mode = "--pick-save" if save else "--pick-folder" if folder else "--pick-file"
    action = "Save" if save else "Choose folder" if folder else "Open"
    name = opts.get("current_name", "")
    start = os.fsdecode(bytes(opts.get("current_folder", ())).rstrip(b"\0"))
    if save and opts.get("current_file"):
        current = os.fsdecode(bytes(opts["current_file"]).rstrip(b"\0"))
        start, filename = os.path.split(current)
        name = name or filename
    if not os.path.isdir(start):
        start = str(Path.home())
    argv = [ARTERY, mode, start, title or action,
            opts.get("accept_label", action).replace("_", ""), name,
            "1" if not save and opts.get("multiple") else "0"]
    filters = opts.get("filters", [])
    current = opts.get("current_filter")
    if not filters and current:
        filters = [current]
    if filters and not folder:
        active = filters.index(current) if current in filters else 0
        items = [{"label": label, "patterns": [pattern for _type, pattern in rules]}
                 for label, rules in filters]
        argv.append(json.dumps({"active": active, "items": items}))
    return argv


def gtk_needed(method, opts):
    if method == "SaveFiles" or opts.get("choices"):
        return True
    filters = list(opts.get("filters", []))
    if opts.get("current_filter"):
        filters.append(opts["current_filter"])
    return any(kind != 0 or "[" in pattern or "\\" in pattern
               for _label, rules in filters for kind, pattern in rules)


def reply(invocation, response, results=None):
    invocation.return_value(GLib.Variant("(ua{sv})", (response, results or {})))


def manager_call(_bus, _sender, _path, _iface, method, params, invocation):
    uris, startup = params.unpack()
    if method == "ShowItemProperties":
        invocation.return_dbus_error("org.freedesktop.DBus.Error.NotSupported",
                                     "Artery has no separate properties window")
        return
    paths = [local_path(uri) for uri in uris]
    if any(path is None for path in paths):
        invocation.return_dbus_error("org.freedesktop.DBus.Error.InvalidArgs",
                                     "Artery requires local file URIs")
        return
    launcher = Gio.SubprocessLauncher.new(Gio.SubprocessFlags.NONE)
    if startup:
        launcher.setenv("DESKTOP_STARTUP_ID", startup, True)
    try:
        for path in paths:
            args = [ARTERY, "--reveal", path] if method == "ShowItems" and path != "/" else [ARTERY, path]
            launcher.spawnv(args)
    except GLib.Error as error:
        invocation.return_dbus_error("org.freedesktop.DBus.Error.Failed", error.message)
        return
    invocation.return_value(None)


class Portal:
    def __init__(self, bus):
        self.bus = bus
        self.requests = {}
        bus.register_object(DESKTOP_PATH, CHOOSER_INFO, self.choose)
        bus.signal_subscribe(
            "org.freedesktop.DBus", "org.freedesktop.DBus", "NameOwnerChanged",
            "/org/freedesktop/DBus", DESKTOP, Gio.DBusSignalFlags.NONE,
            self.owner_changed,
        )

    def owner_changed(self, _bus, _sender, _path, _iface, _signal, params):
        _, old_owner, _ = params.unpack()
        for request in list(self.requests.values()):
            if request.sender == old_owner:
                request.cancel()

    def choose(self, bus, sender, _path, _iface, method, params, invocation):
        try:
            owner, = bus.call_sync(
                "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                "GetNameOwner", GLib.Variant("(s)", (DESKTOP,)), GLib.VariantType.new("(s)"),
                Gio.DBusCallFlags.NONE, 2000, None,
            ).unpack()
        except GLib.Error:
            owner = None
        if owner != sender:
            invocation.return_dbus_error("org.freedesktop.DBus.Error.AccessDenied",
                                         "Use the public FileChooser portal")
            return
        handle, _app, _parent, title, opts = params.unpack()
        if handle in self.requests:
            invocation.return_dbus_error("org.freedesktop.DBus.Error.InvalidArgs",
                                         "Duplicate request handle")
            return
        request = PickerRequest(self, handle, sender, invocation)
        self.requests[handle] = request
        # GTK handles portal features the Artery picker does not expose.
        if gtk_needed(method, opts):
            request.use_gtk(method, params)
        else:
            request.launch(picker_args(method, title, opts), method, params)


class PickerRequest:
    def __init__(self, portal, handle, sender, invocation):
        self.portal = portal
        self.handle = handle
        self.sender = sender
        self.invocation = invocation
        self.child = None
        self.gtk = False
        self.closed = False
        self.registration = portal.bus.register_object(handle, REQUEST_INFO, self.close)

    def launch(self, argv, method, params):
        try:
            self.child = Gio.Subprocess.new(argv, Gio.SubprocessFlags.STDOUT_PIPE)
        except GLib.Error:
            self.use_gtk(method, params)
            return
        self.child.communicate_async(None, None, self.picked, (method, params))

    def picked(self, child, result, fallback):
        if self.closed:
            return
        try:
            _, output, _ = child.communicate_finish(result)
            data = output.get_data()
            if child.get_successful() and data and data.endswith(b"\0"):
                values = data[:-1].split(b"\0")
                results = {}
                if values[0].startswith(b"filter="):
                    index = int(values.pop(0).split(b"=", 1)[1])
                    opts = fallback[1].unpack()[4]
                    filters = opts.get("filters") or [opts["current_filter"]]
                    if 0 <= index < len(filters):
                        results["current_filter"] = GLib.Variant("(sa(us))", filters[index])
                paths = [os.fsdecode(value) for value in values]
                if paths and all(os.path.isabs(path) for path in paths):
                    results["uris"] = GLib.Variant("as", [Gio.File.new_for_path(path).get_uri() for path in paths])
                    self.finish(0, results)
                    return
            if child.get_if_exited() and child.get_exit_status() == 1:
                self.finish(1)
                return
        except (GLib.Error, KeyError, ValueError):
            pass
        self.use_gtk(*fallback)

    def use_gtk(self, method, params):
        self.gtk = True
        self.portal.bus.call(
            GTK, DESKTOP_PATH, CHOOSER, method, params, GLib.VariantType.new("(ua{sv})"),
            Gio.DBusCallFlags.NONE, 2147483647, None, self.gtk_done,
        )

    def gtk_done(self, bus, result):
        if self.closed:
            return
        try:
            response = bus.call_finish(result)
        except GLib.Error:
            self.finish(2)
            return
        self.unregister()
        self.invocation.return_value(response)

    def close(self, _bus, sender, _path, _iface, _method, _params, invocation):
        if sender != self.sender:
            invocation.return_dbus_error("org.freedesktop.DBus.Error.AccessDenied",
                                         "This request belongs to another caller")
            return
        self.cancel()
        invocation.return_value(None)

    def cancel(self):
        if self.gtk:
            self.portal.bus.call(
                GTK, self.handle, REQUEST, "Close", None, None,
                Gio.DBusCallFlags.NO_AUTO_START, 2000, None, None,
            )
        elif self.child:
            self.child.force_exit()
        self.finish(1)

    def unregister(self):
        self.closed = True
        self.portal.bus.unregister_object(self.registration)
        del self.portal.requests[self.handle]

    def finish(self, response, results=None):
        self.unregister()
        reply(self.invocation, response, results)


def main():
    name = {"portal": BACKEND, "manager": MANAGER}[sys.argv[1]]
    loop = GLib.MainLoop()

    def setup(bus, _name):
        if name == BACKEND:
            Portal(bus)
        else:
            bus.register_object(MANAGER_PATH, MANAGER_INFO, manager_call)

    owner = Gio.bus_own_name(Gio.BusType.SESSION, name, Gio.BusNameOwnerFlags.NONE,
                             setup, None, lambda *_: loop.quit())
    loop.run()
    Gio.bus_unown_name(owner)


if __name__ == "__main__":
    main()

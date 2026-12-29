<p align="center">
  <img src="assets/hero.svg" alt="ARTERY, a file explorer written in Blood" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/blood-0.0.23-dc1f3a?style=flat-square&labelColor=131211" alt="Blood 0.0.23">
  <img src="https://img.shields.io/badge/window-pkg%2Fui_%2B_wgpu-f2f0eb?style=flat-square&labelColor=131211" alt="pkg/ui and wgpu">
  <img src="https://img.shields.io/badge/tests-51%2F51_passing-84e6ae?style=flat-square&labelColor=131211" alt="51 of 51 tests passing">
  <img src="https://img.shields.io/badge/lint-0_findings-dc1f3a?style=flat-square&labelColor=131211" alt="0 lint findings">
  <img src="https://img.shields.io/badge/platform-linux_wayland-a2a2a2?style=flat-square&labelColor=131211" alt="Linux, Wayland">
  <img src="https://img.shields.io/badge/license-MIT-9e9a94?style=flat-square&labelColor=131211" alt="MIT">
</p>

<p align="center">
  a file explorer for linux that works like the macOS Finder, written in <strong>Blood</strong>.<br/>
  black, grays and white · line icons · round corners · made to be clicked, quick with keys.<br/>
  part of the Blood ecosystem with <a href="https://github.com/xyzleonn/bloodline">bloodline</a>, <a href="https://github.com/xyzleonn/blood-notes">blood-notes</a> &amp; <a href="https://github.com/xyzleonn/blood-dotfiles">blood-dotfiles</a>.
</p>

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` preview

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/tour.png">
    <img src="assets/tour.webp" alt="Artery showing a folder as a list, as icons with the right-click menu, in columns and as a gallery" width="100%">
  </picture>
</p>

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` features

- **Laid out like the Finder:** a sidebar with places and drives, a toolbar, tabs, a path bar where every part is a button, and a status line.
- **Four views:** icons, list, columns and gallery, with small pictures for images and videos. Folders open in place inside the list.
- **Quick Look** with `Space`, Get Info, and a preview on the right.
- **Rename in place,** pull a frame around files to select them, sort by a click on a column title.
- **Search** the shown folder, or all folders below it, and work with the results as in any folder.
- **Open with** lists the installed programs for a file, also those that run in a terminal.
- **Your own folders** in the sidebar.
- **Nothing gets written over:** a taken name becomes `name (2)`. Delete moves to the trash, and `Ctrl+Z` undoes copy, move, rename, new folder and trash.
- **Drag and drop** inside the window and to and from other programs.
- **Drives:** click to mount, `⏏` to unmount and power off.
- **Archives:** compress to zip, extract zip, tar, 7z, rar and iso.
- **Network folders:** `Ctrl+L`, then `sftp://host/folder` or `smb://host/share`.

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` architecture

<p align="center">
  <img src="assets/architecture.svg" alt="Blood pkg/ui draws the window, Artery keeps the state, system tools do the file work" width="100%">
</p>

<p align="center">
  <img src="assets/languages.svg" alt="Source by language, mostly Blood" width="100%">
</p>

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` install &amp; run (linux, wayland)

Needs: **Blood 0.0.23**, Clang 19+, Git, a Vulkan driver, [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases) v29 unpacked to `~/.local/wgpu-native`, the Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig development packages, the **Inter** and **JetBrainsMono Nerd Font** fonts, and `python3`, `xdg-utils`, `gio`, `udisks2`, `fd`, `libarchive` (`bsdtar`) and `ffmpegthumbnailer`. Open Terminal Here uses `foot`.

```sh
git clone https://github.com/xyzleonn/artery.git
cd artery
./install.sh               # program, launcher and app menu entry
./install.sh --default     # also make it the file manager
./install.sh --undefault   # restore the previous folder handler
./install.sh --desktop     # also handle Open/Save dialogs and Show in Folder
./install.sh --no-desktop  # restore the previous desktop integration
```

`--default` sets the handler for folders. With [blood-dotfiles](https://github.com/xyzleonn/blood-dotfiles) it also sets `Super+E` and the start menu.

`--desktop` requires a systemd user session, Python GObject bindings, and `xdg-desktop-portal-gtk`. It enables Artery for dialogs that use the desktop portal, for Bloodline's folder picker, and for Show in Folder. Artery handles files, folders, multiple selection, save names, and simple filename filters. GTK handles requests with MIME filters, custom choices, and batch saves. Apps with their own dialog may still show it.

The first build clones Blood v0.0.23 into `~/.cache/artery`, because `pkg/ui` only builds on Linux from inside Blood's own repository. It applies [`patches/`](patches/) there, which adds right and middle mouse buttons and drag and drop to Blood's Wayland code.

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` shortcuts

`F1` shows them in the app. They follow the Finder, with Ctrl in place of Command.

| Key | Does |
|---|---|
| Ctrl+O, Ctrl+Down | open |
| Ctrl+Up, Alt+Up, Backspace | enclosing folder |
| Alt+Left, Alt+Right | back, forward |
| Enter, F2 | rename |
| Space | Quick Look |
| Ctrl+I, Alt+Enter | Get Info |
| Ctrl+1 to Ctrl+4 | icons, list, columns, gallery |
| Right, Left in the list | open a folder in place, close it |
| Letters | jump to a name |
| Shift+arrows, Shift+click | select a range |
| Ctrl+click | add to the selection |
| Ctrl+A | select all |
| Ctrl+C, Ctrl+X, Ctrl+V | copy, cut, paste |
| Ctrl+D | duplicate |
| Ctrl+Backspace, Delete | move to the trash |
| Ctrl+Z | undo |
| Ctrl+Shift+N | new folder |
| Ctrl+N, Ctrl+T | new window, new tab |
| Ctrl+W, Ctrl+Tab | close tab, next tab |
| Ctrl+F | search this folder |
| Ctrl+Shift+F | search all folders below |
| Ctrl+L, Ctrl+Shift+G | go to a folder or a network address |
| Ctrl+Shift+H, D, O | home, Desktop, Documents |
| Ctrl+Alt+L | Downloads |
| Ctrl+Alt+T | add a folder to the sidebar |
| Ctrl+H | hidden files |
| Ctrl+Shift+P | preview on the right |
| Ctrl+E | eject the drive you are on |
| F5, Ctrl+R | refresh |
| Ctrl+Q | quit |

With the mouse: click to select, double-click to open, click the arrow beside a folder to look inside it, right-click for the menu. There are no window buttons; the window manager does that.

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` not yet

- No progress bar for large copies.
- A network password cannot be typed: use SSH keys or a saved password.
- A slow drive or network mount can freeze the window for a while.
- Developed and tried on one machine (CachyOS, Hyprland).

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` verification

```sh
./build.sh test
./build.sh check                 # type check and lint
blood run tools/assets.blood     # redraws assets/ and the icon
```

<p align="center">
  <sub>MIT License · the patch changes code from <a href="https://github.com/anomalyco/blood">anomalyco/blood</a> (MIT © Anomaly).</sub>
</p>

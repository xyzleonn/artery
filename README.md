<p align="center">
  <img src="assets/hero.svg" alt="ARTERY, a file explorer written in Blood" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/blood-0.0.23-dc1f3a?style=flat-square&labelColor=131211" alt="Blood 0.0.23">
  <img src="https://img.shields.io/badge/window-pkg%2Fui_%2B_wgpu-f2f0eb?style=flat-square&labelColor=131211" alt="pkg/ui and wgpu">
  <img src="https://img.shields.io/badge/tests-40%2F40_passing-84e6ae?style=flat-square&labelColor=131211" alt="40 of 40 tests passing">
  <img src="https://img.shields.io/badge/lint-0_findings-dc1f3a?style=flat-square&labelColor=131211" alt="0 lint findings">
  <img src="https://img.shields.io/badge/platform-linux_wayland-a2a2a2?style=flat-square&labelColor=131211" alt="Linux, Wayland">
  <img src="https://img.shields.io/badge/license-MIT-9e9a94?style=flat-square&labelColor=131211" alt="MIT">
</p>

<p align="center">
  a sharp file explorer for linux, written in <strong>Blood</strong>.<br/>
  near-black ground (<code>#0a0a0a</code>) · one accent (<code>#dc1f3a</code>) · square corners · made to be clicked, quick with keys.<br/>
  part of the Blood ecosystem with <a href="https://github.com/xyzleonn/bloodline">bloodline</a>, <a href="https://github.com/xyzleonn/blood-notes">blood-notes</a> &amp; <a href="https://github.com/xyzleonn/blood-dotfiles">blood-dotfiles</a>.
</p>

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` preview

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/tour.png">
    <img src="assets/tour.webp" alt="Artery showing a folder, a picture preview in a second tab, the right-click menu and the list of shortcuts" width="100%">
  </picture>
</p>

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` features

- **An ordinary explorer:** back, forward and up, a path where every part is a button, tabs, places and drives on the left.
- **A table you can sort** by name, size or date, with small pictures for images and videos.
- **Search** the shown folder, or all folders below it, and work with the results as in any folder.
- **Open with** lists the installed programs for a file, also those that run in a terminal.
- **Pinned folders** in the sidebar, and properties of a file.
- **A preview panel** with text, pictures, video frames or the contents of a folder.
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

Needs: **Blood 0.0.23**, Clang 19+, Git, a Vulkan driver, [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases) v29 unpacked to `~/.local/wgpu-native`, the Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig development packages, the **JetBrainsMono Nerd Font** and **Anton** fonts, and `python3`, `xdg-utils`, `gio`, `udisks2`, `fd`, `libarchive` (`bsdtar`) and `ffmpegthumbnailer`. The terminal button opens `foot`.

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

`F1` or the keyboard button shows them in the app. `Alt+Left` and `Alt+Right` go back and forward.

| Key | Does |
|---|---|
| Up, Down, PageUp, PageDown, Home, End | move |
| Right or Enter | open |
| Left or Backspace | folder above |
| Ctrl+F | search this folder |
| Ctrl+Shift+F | search all folders below |
| Ctrl+D | pin or unpin this folder |
| Alt+Enter | properties |
| P | open the file in Iris |
| F5, Ctrl+R | refresh |
| Ctrl+Shift+N | new folder |
| F2 | rename |
| Delete | move to the trash |
| Ctrl+H | show hidden files |
| Ctrl+E | eject the drive you are on |
| Ctrl+L | type a path or a network address |
| Space, Shift+Up/Down, Ctrl+click | mark entries |
| Ctrl+A | mark all |
| Ctrl+C, Ctrl+X, Ctrl+V | copy, cut, paste |
| Ctrl+Z | undo |
| Ctrl+T, Ctrl+W, Ctrl+Tab | new tab, close tab, next tab |
| Escape | drop the marks, then the clipboard |
| Ctrl+Q | quit |

With the mouse: click a folder to enter it, double-click a file to open it, wheel to move, right-click for the menu.

<p align="center">
  <img src="assets/divider.svg" width="100%" alt="" />
</p>

## `▸` not yet

- No progress bar for large copies.
- A network password cannot be typed: use SSH keys or a saved password.
- A slow drive or network mount can freeze the window for a while.
- Other programs' "choose a file" dialogs do not use Artery.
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

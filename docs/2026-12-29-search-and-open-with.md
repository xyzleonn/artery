# Search in subfolders and "Open with"

Both were missing for daily use: finding a file without knowing its folder, and opening it with a
program other than the default one.

**Search.** `Ctrl+Shift+F`, or "Subfolders too" while filtering. `fd` looks for the text in names below
the shown folder, for at most 5 seconds and 500 hits; hidden files only when they are shown. The hits
fill the normal table with their path from the folder, so sorting, marking, copying, trash, dragging and
compressing work on them unchanged. Escape or Backspace returns to the folder, "show in folder" goes to
the hit. Renaming goes there first.

**Open with.** The menu asks `gio mime` for the programs of the file's type and shows their names.
`gio launch` starts them. Programs that want a terminal start in `foot`, which `gio` does not know.

Considered and left out: a separate result window (would need its own copies of every action), an index
(a search of the whole home folder takes well under a second), and changing the default program.

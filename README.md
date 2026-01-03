# Photo Library Cleanup Toolkit

A set of small Python scripts I built to prep years of accumulated photos and
videos (many exported from WhatsApp, scattered across nested folders) before
uploading them to personal cloud storage.

The goal: a clean, flat, duplicate-free library with correct timestamps —
so photos are easy to find and organize once they're in the cloud, instead
of uploading a mess and sorting it out later.

## What's included

- **move_media.py** — Flattens all photos/videos from nested subfolders into
  one main folder, safely renaming on filename collisions.
- **find_duplicates.py** — Detects duplicate files (by name, extension, size,
  and content hash) and lets you review and delete them.
- **find_corrupt_files.py** — Scans for unreadable/corrupt files (e.g. failed
  transfers) so they don't get uploaded silently.
- **update_whatsapp_dates.py** — Fixes file creation/modification dates for
  WhatsApp-exported media, using the timestamp embedded in the filename
  (e.g. `PHOTO-2018-12-01-22-39-09.jpg`) instead of the export date.

## Typical workflow

1. `move_media.py` — flatten everything into one folder
2. `find_corrupt_files.py` — remove broken files
3. `find_duplicates.py` — remove duplicates
4. `update_whatsapp_dates.py` — restore correct dates
5. Upload the cleaned folder to cloud storage

All scripts are interactive, ask for confirmation before deleting anything,
and use only the Python standard library — no dependencies to install.

> macOS-oriented (uses `SetFile` for date fixing); the rest is cross-platform.

# Watching for changes

Two background tasks, started in `app.py`'s lifespan, keep the index fresh. Both
call `refreshLibrary`, which rescans and, if anything changed, prunes the cache
and queues pre-warm conversions.

## 1. File-system events

`watchfiles.awatch` watches the library recursively. Changes are debounced for
one second, so copying a folder of 100 files triggers a handful of rescans, not
100.

On Linux it uses inotify. **inotify does not see changes made on another machine
to a network share (SMB/NFS)**, so for those set
`SLEEPYDOCS_FORCE_POLLING=true`; watchfiles then polls the tree instead.

## 2. Periodic rescan

Every `SLEEPYDOCS_RESCAN_SECONDS` (default 300) a full rescan runs regardless,
as a safety net for missed events.

## Why rescan instead of applying events

Applying individual events (create/modify/move/delete, with renames of whole
folders) is error-prone. A full walk is simple, always correct, and fast enough.

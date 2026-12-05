# Configuration

All settings are environment variables, read once at start-up by
`sleepydocs/config.py`.

| Variable                    | Default      | Meaning                                              |
| --------------------------- | ------------ | ---------------------------------------------------- |
| `SLEEPYDOCS_LIBRARY`        | `/library`   | Folder to serve. Read-only is fine. Must exist.      |
| `SLEEPYDOCS_CACHE`          | `/cache`     | Writable folder for converted files.                 |
| `SLEEPYDOCS_HOST`           | `0.0.0.0`    | Interface to bind.                                   |
| `SLEEPYDOCS_PORT`           | `8734`       | Port to bind.                                        |
| `SLEEPYDOCS_TITLE`          | `SleepyDocs` | Name shown in the app, catalog and Kobo page.        |
| `SLEEPYDOCS_PREWARM`        | `true`       | Convert everything to EPUB in the background.        |
| `SLEEPYDOCS_FORCE_POLLING`  | `false`      | Poll for changes; needed for SMB/NFS libraries.      |
| `SLEEPYDOCS_RESCAN_SECONDS` | `300`        | Interval of the safety-net full rescan.              |

Booleans accept `1`, `true`, `yes`, `on` (any case); anything else is false.

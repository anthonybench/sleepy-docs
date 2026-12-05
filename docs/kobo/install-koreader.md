# Installing KOReader on a Kobo

Repeat for each Kobo. It takes about ten minutes and does not erase anything.
Check [KOReader's Kobo page](https://github.com/koreader/koreader/wiki/Installation-on-Kobo-devices)
for model-specific notes, especially for very new devices.

## Before you start

- Update the Kobo to the latest firmware (Settings → Device information) and
  sync once, so a firmware update does not arrive in the middle of setup.
- Connect it to your computer with USB and tap **Connect**. It mounts as a drive
  named `KOBOeReader`.
- The folders you need (`.kobo`, `.adds`) are hidden: on macOS press
  **Cmd + Shift + .** in Finder; on Windows enable "Hidden items" in Explorer.

## Option A: one-click installer (easiest)

NiLuJe's "One-Click Install Packages for KOReader & Plato", linked from the
KOReader wiki page above, installs everything with a script: download it, run
`install.sh` (macOS/Linux) or `install.bat` (Windows) with the Kobo connected,
and follow the prompts. Then go to [connect-koreader.md](connect-koreader.md).

## Option B: manual install (NickelMenu)

1. **Install NickelMenu** (adds a menu entry to launch KOReader).
   Download `KoboRoot.tgz` from the
   [NickelMenu releases](https://github.com/pgaskin/NickelMenu/releases) and copy
   it into the Kobo's `.kobo/` folder. Eject; the Kobo installs it and reboots.
2. **Copy KOReader.** Download the latest `koreader-kobo-*.zip` from the
   [KOReader releases](https://github.com/koreader/koreader/releases). Connect
   the Kobo again and extract the zip into `.adds/` so you end up with
   `.adds/koreader/`.
3. **Add the menu entry.** Create a plain-text file `.adds/nm/koreader`
   containing exactly:

   ```txt
   menu_item:main:KOReader:cmd_spawn:quiet:exec /mnt/onboard/.adds/koreader/koreader.sh
   ```

4. Eject. A new **NickelMenu** icon appears at the bottom right of the home
   screen; its **KOReader** entry starts KOReader.

## Living with it

- Exit KOReader from its top menu (☰ → Exit) to get back to the stock software.
- Kobo firmware updates may remove NickelMenu; reinstall `KoboRoot.tgz` if the
  menu disappears. KOReader's files are kept.
- KOReader updates itself: ☰ → Tools/Help → Update.

## Undo

Delete `.adds/koreader/`, and remove NickelMenu by creating an empty file
`.adds/nm/uninstall` and rebooting. The Kobo is then as it was.

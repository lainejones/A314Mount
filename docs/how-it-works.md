# How A314Mount works, and building it

The a314 disk service on the Pi (see Niklas Ekström's
[`Software/disk`](https://github.com/niklasekstrom/a314/tree/main/Software/disk))
runs a tiny line-based TCP server (default `localhost:23890`) that understands
(unit first):

    insert <drive> <pi-path>        mount an image read-only
    insert <drive> -rw <pi-path>    mount writable
    eject  <drive>                  unmount

`<drive>` is `0`–`3` (`PD0:`–`PD3:`). The image can be an **ADF** (exactly
901120 bytes → floppy geometry) or an **HDF** (≥1 MB, a multiple of 16 kB → hard-
disk geometry). The service infers geometry from the file size; see **ADF vs
HDF** below.

A314Mount reaches it over **`bsdsocket.library`** (provided by **a314bsd**, so
socket ops run Pi-side and `127.0.0.1` *is* the Pi). It opens a socket, sends
one line, and reports the result. **Verified end-to-end on a real A1200** (CLI
and GUI both insert/eject `PD0:`/`PD1:`).

## What the installer does

The release archive unpacks to an `A314Mount` drawer (with `A314Mount.info`
beside it) holding `A314Mount`, `A314MountGUI` + `A314MountGUI.info`,
`Install` + `Install.info`, `A314Mount.guide` + `.info`, `PD0`–`PD3`,
`mkhdfmount.py`, `README.md` and `LICENSE`. Copy the drawer onto the Amiga
(AmigaOS 3.0+). Use the **`.lha`** — a `.zip` can't carry AmigaDOS protection
bits, so after unpacking a `.zip` run `protect A314Mount +e` and
`protect A314MountGUI +e` in the drawer (the installer also sets `+e` on what it
copies). Then either:

* **Double-click `Install`** from Workbench — its icon (`Install.info`) is a
  WBPROJECT whose *Default Tool* is `IconX`, so Workbench runs the script and
  installs to `SYS:Utilities`; or
* **From a Shell** in the drawer:

      Execute Install                 ; GUI -> SYS:Utilities, CLI -> C:
      Execute Install SYS:Tools       ; ...or name your own drawer (Shell only)

The installer drops **`A314MountGUI` + its icon** into the chosen drawer so you
can double-click it from Workbench, copies the **`A314Mount`** CLI to `C:`, and
— if `DEVS:a314disk.device` is present — installs the `PD0:`–`PD3:` drive
descriptors to `DEVS:DOSDrivers/`. The `A314Mount` drawer arrives with a plain
drawer icon; the installer gives it (and a drawer it makes for the GUI) your
Workbench's own drawer icon. It stops without installing anything on
an OS older than 3.0. After that, `Mount PD0:` (or a reboot) brings
the drive up; the first access to it starts the Pi daemon.

To install by hand instead: copy `A314MountGUI` and `A314MountGUI.info` together
into any drawer (keep the `.info` next to the executable — that's the icon
Workbench needs to launch it), and copy `A314Mount` to `C:`.


## Notes (confirmed on the real rig)

* **Argument order is unit-first** (`insert <unit> [-rw] <path>`); the engine
  auto-retries the `-rw`-first form if a daemon ever rejects it.
* **`127.0.0.1` is the Pi** — a314bsd runs socket ops Pi-side, so localhost is
  correct and no LAN IP is needed.
* The disk daemon has **no directory-listing command**, which is why the GUI's
  browser shells out to the stock `pi` command instead of asking the daemon —
  and why A314Mount needs no changes to any a314 software.
* A314Mount prints `PDn: inserted/ejected` but usually *not* the daemon's reply
  text: a314bsd doesn't honour `SO_RCVTIMEO`, so the engine (by design, to never
  hang) skips the blocking read. The operation still succeeds.

## Building

    wsl -e bash -lc 'cd /mnt/c/projects/A314Mount && sh build.sh'

Note: build.sh strips at link time (`gcc -s`). Do **not** post-strip with
`m68k-amigaos-strip` — it corrupts the hunk relocations and the binary crashes
at startup.

To rebuild the release drawer from source: `sh build.sh` (in WSL), then
`python3 tools/mkpkg.py` — it stages `out/release/A314Mount/` and
`out/release/A314Mount.info`.

## Testing

* **Command construction** is verified on the host under vamos with `SHOW`
  (no socket needed):

      wsl -e bash -lc 'cd /mnt/c/projects/A314Mount && ~/amitools-venv/bin/vamos out/A314Mount INSERT /home/pi/wb.adf SHOW'

* **The live socket** needs the real A1200 + a314bsd. To test safely first, run
  `tools/mock_daemon.py <port>` on the Pi (a spare port), point A314Mount at that
  HOST/PORT, and watch it log the exact command — no real floppy swaps.

## Layout

    src/a314disk.c / .h   bsdsocket engine + command builders
    src/cli.c             command-line front end
    src/gui.c             GadTools GUI front end (menus, settings pages)
    src/amigui.c / .h     shared About box + settings-page frame + ENV:/ENVARC: files
    build.sh              build both with amiga-gcc
    tools/mkpkg.py        stage the release drawer in out/release/
    tools/mock_daemon.py  a safe stand-in daemon for testing
    install/Install       AmigaDOS installer (Execute Install)
    install/Install.info  double-click icon (WBPROJECT, DefaultTool IconX)
    install/PD0..PD3      DEVS:DOSDrivers descriptors for the floppy drives
    install/mkhdfmount.py generate a matching-geometry mount entry for an HDF
    install/A314Mount.guide       AmigaGuide manual (open with MultiView)
    install/A314Mount.guide.info  document icon (WBPROJECT, DefaultTool MultiView)
    install/A314Mount.info        drawer icon for the whole package (WBDRAWER)
    install/A314MountGUI.info     the GUI's tool icon (WBTOOL)

## Possible future work

* Read icon **ToolTypes** (HOST/PORT/DRIVE/ADF) too, with `A314Mount.prefs`
  applied on top of them (the Settings menu already keeps these defaults).
* Expose the disk daemon as a native `a314.device` service to drop the
  `bsdsocket` dependency entirely.

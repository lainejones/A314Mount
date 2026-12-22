# Using A314Mount

The same is in `A314Mount.guide` on the Amiga.

## The command

    A314Mount INSERT [DRIVE n] <adf> [RW] [HOST h] [PORT p] [SHOW]
    A314Mount EJECT  [DRIVE n]        [HOST h] [PORT p] [SHOW]

* `INSERT` / `EJECT` — pick one.
* `DRIVE` — `0` = `PD0:` (default) … `3` = `PD3:`.
* `<adf>` — **Pi-side** path of the ADF or HDF (e.g. `/home/pi/Workbench.adf`).
* `RW` — mount writable (default is read-only).
* `HOST` / `PORT` — daemon target (default `127.0.0.1` / `23890`). HOST must be
  a numeric IP.
* `SHOW` — print the command that *would* be sent, don't send it (dry run).

Examples

    A314Mount INSERT /home/pi/Workbench.adf          ; PD0:, read-only
    A314Mount INSERT DRIVE 1 /home/pi/games.adf RW   ; PD1:, writable
    A314Mount EJECT                                  ; eject PD0:
    A314Mount EJECT DRIVE 1

## The window

**Double-click `A314MountGUI`** from Workbench (its `.info` icon is the green-
badged floppy), or run it from a Shell. Pick the **Drive** (PD0:–PD3:), set the
**Image**, tick **Read-write** if needed, and click **Insert** or **Eject**.
**Host** / **Port** default to `127.0.0.1` / `23890`. The status line shows the
result (e.g. `PD0: inserted`). The window is **resizable** (drag the size
gadget) — it stretches horizontally and the string fields grow with it. It
opens 440 pixels wide and fits a 640x200 NTSC screen with Topaz 8; if the
screen font would make it too big, it uses Topaz 8.

**In 0.1.3 the folder button can be invisible** on the Amiga's own screens (OCS, ECS, AGA) when the
machine has fast memory. Click **Insert** with the Image field empty, or press Amiga-O: both open
the same browser.

## Menus (right mouse button)

| Menu | Item | Keys |
|---|---|---|
| Project | About... (version, licence) | |
| | Quit | Amiga-Q |
| Disk | Insert | Amiga-I |
| | Eject | Amiga-E |
| | Choose image... (the Pi browser) | Amiga-O |
| | Drive PD0: … PD3: | Amiga-0 … Amiga-3 |
| | Read-write (toggle) | Amiga-W |
| Settings | Connection... (host, port) | |
| | Drive and browser... (start drive, Read-write, browser start directory) | |
| | Snapshot window / Unsnapshot window | |

## Settings

Each Settings page has **Save** / **Use** / **Defaults** / **Cancel**, like the
system prefs editors: **Save** writes `ENV:A314Mount.prefs` *and*
`ENVARC:A314Mount.prefs` (kept), **Use** writes `ENV:` only (until the next
reboot). The values take effect in the window at once and are what it starts
with next time. The file is plain text, one `KEY=value` a line:

    HOST=127.0.0.1
    PORT=23890
    DRIVE=0          ; 0-3 = PD0:-PD3:
    RW=0             ; 1 = Read-write ticked
    BROWSE=/home     ; where the Pi browser starts
    WINDOW=x,y,w,h   ; Settings > Snapshot window

**Precedence:** built-in defaults, then the file (`ENV:` first, else
`ENVARC:`). The GUI reads no icon tooltypes, so there is nothing for the file
to override. **Snapshot window** saves the window's place and width (always to
both `ENV:` and `ENVARC:`); it is kept on the screen when it opens.
**Unsnapshot window** goes back to the default place and size.

Set the **Image** two ways: type the Pi-side path, **or click the folder button**
at the end of the Image row (clicking Insert with an empty field opens it too).
That opens a **built-in Pi directory browser** and shows the directory in a
scrolling list (subdirectories first with a trailing `/`, then `.adf`/`.hdf`/
`.adz` files). Select an entry and **Open** to descend into a directory or pick a
file; **Parent** goes up. Picking a file drops its **absolute Pi path** straight
into the Image field — it can reach **anywhere on the Pi** you can read, not just
the a314 share. It starts at **`/home`** — set **Browse from** under
**Settings > Drive and browser...** to wherever you keep your images.
Wherever it starts, **Parent** walks up, so nothing is out of reach.

> **Fully standalone — no a314 software is modified.** The browser lists Pi
> directories by running the stock **`pi`** command (`C:pi ls -1Ap <dir>`, the
> a314 `picmd` service) and parsing its output, so it needs only what a normal
> a314 install already has (`pi` in `C:` + the `picmd` service). `pi` refuses a
> non-interactive stdin, so the browser hands it an `AUTO` console handle (which
> stays hidden). No disk-daemon patch is required for anything.

The icon is a dual-format `.info` (classic 4-colour planar + OS 3.5 colour),
committed as `install/A314MountGUI.info`.

## ADF vs HDF

Both go into the same `PD0:`–`PD3:` drives via the same `INSERT`/`EJECT` — the
only difference is the **mount-list geometry** the drive was created with:

* **ADF** — all floppies are 901120 bytes, so the stock `PD0:`–`PD3:`
  descriptors (`install/PD0`…`PD3`, floppy geometry) work for any ADF. Nothing
  extra to do.
* **HDF** — geometry is per-image (`Surfaces=1, BlocksPerTrack=32,
  HighCyl = size/16384 − 1`), and the Amiga mount entry **must match the image**
  or the filesystem reads the wrong blocks. Generate a correct entry with the
  bundled helper (runs on the Pi or host, pure Python):

      python3 install/mkhdfmount.py /home/pi/work.hdf 2 WORK   > WORK
      # or, without the file handy:  mkhdfmount.py --size 4194304 2 WORK

  Copy the result to `DEVS:DOSDrivers/WORK` on the Amiga, `Mount WORK:`, then
  `A314Mount INSERT DRIVE 2 /home/pi/work.hdf RW`. Use a drive **unit not already
  claimed by a floppy** — a unit's geometry locks to the first image inserted
  after each reboot. HDFs are almost always mounted `RW`. If the HDF is
  FFS-formatted, add the `FileSystem`/`DosType` lines the helper notes.

## If something doesn't work

- **"Cannot reach the disk daemon":** the drive isn't up yet. `Mount PD0:`, then use it once
  (`dir PD0:`): that starts the daemon on the Pi.
- **"No bsdsocket.library":** a314bsd isn't running. Start it first.
- **"Host must be a numeric IP":** names aren't looked up. The default, `127.0.0.1`, is right.
- **An HDF shows garbage or won't validate:** its mount entry doesn't match the image. Make it again
  with `mkhdfmount.py`, see [ADF vs HDF](#adf-vs-hdf).

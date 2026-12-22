# A314Mount

Swap the disk images in an [A314](https://github.com/niklasekstrom/a314)'s emulated drives
(`PD0:` to `PD3:`) from the Amiga, instead of typing at the Raspberry Pi.

![The A314Mount window](docs/a314mount.png)

From a Shell:

```
A314Mount INSERT DRIVE 1 /home/pi/games.adf RW
A314Mount EJECT  DRIVE 1
```

## What it does

- **ADF floppy images and HDF hard disk images**, read-only or writable.
- **A window for Workbench**, with a browser that lists the Pi's own directories.
- **A Shell command**, for scripts.
- **Changes nothing on the Pi:** it uses only what a normal A314 set-up already has.

It was tested on a real Amiga 1200 with OS 3.2.

## What you need

- AmigaOS 3.0 or newer.
- A working A314 with its **disk driver** (`a314disk.device` in `DEVS:`).
- **[a314bsd](https://github.com/lainejones/a314bsd)** as the TCP/IP stack. The A314's disk service
  answers only on the Pi itself, and a314bsd is what makes `127.0.0.1` mean the Pi. A stack that
  runs on the Amiga (Roadshow, PrismNet and so on) can't reach it.
- For the browser only: the A314's `pi` command in `C:`.

## Installing

1. Get the `.lha` from the
   [latest release](https://github.com/lainejones/A314Mount/releases/latest) and unpack it on
   the Amiga.
2. Double-click `Install`. The window goes to `SYS:Utilities`, the command to `C:`, and the `PD0:` to
   `PD3:` drives to `DEVS:DOSDrivers`.
3. `Mount PD0:` (or reboot), then `dir PD0:` once. That starts the disk service on the Pi.
4. Open `A314MountGUI`, pick an image and click **Insert**.

**An HDF needs a mount entry of its own**, made to fit the image:
[how to](docs/using.md#adf-vs-hdf).

## More

- [Using it](docs/using.md): the command, the window, settings, ADF and HDF, problems
- [How it works, and building it](docs/how-it-works.md)
- `A314Mount.guide` in the archive has the manual for reading on the Amiga

## Licence

MIT, see [LICENSE](LICENSE). It is a front end for the disk service of Niklas Ekström's
[A314](https://github.com/niklasekstrom/a314).

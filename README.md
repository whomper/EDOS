# EDOS

<img src="docs/icon.png" width="96" align="right" alt="EDOS icon: a screen with EDOS's menu and a 5.25-inch disk">

A menu-driven Disk Utility Package for Atari 8-bit computers, written in 6502 assembly with MAC/65,
running on top of MyDOS, SpartaDOS or DOS 2.5.
**Highlights**

- **Every disk job on one screen,** one key each: directory, copy, duplicate, erase, rename,
  protect, format, binary load and save, compare.
- **The same on MyDOS, SpartaDOS and DOS 2.5:** EDOS works through CIO and SIO.
- **Big, fast copies:** Copy Files and Duplicate Disk go through an XL or XE's extended memory, and
  use a drive's own fast SIO code.
- **Sectors and memory too:** view any file, sector or address 128 bytes at a time.
- **Small and open:** `EDOS.COM` is about 7.3K; the MAC/65 sources are on the disk.

![The EDOS 3.8 main menu: drives 1 and 2, HIGH speed and 512K of extended memory on the status line, and the twenty commands](EDOS.png)

What each command does, and the keys: [docs/COMMANDS.md](docs/COMMANDS.md).

## Getting started

Download from **[Releases](../../releases/latest)**:

| File | What it is |
|---|---|
| `EDOS.ATR` | a bootable SpartaDOS 3.2 disk with EDOS, its font and the MAC/65 sources |
| `EDOS.COM` | the program: a binary load file for any DOS |
| `AERA.FNT` | the AERA family's font; keep it next to `EDOS.COM` |
| `EDOSTEST.ATR` | a test disk with `TESTPLAN.TXT`, 52 checks for a real Atari |

1. Boot `EDOS.ATR` and type `EDOS` at the SpartaDOS prompt.
2. Or copy `EDOS.COM` and `AERA.FNT` to your own DOS disk and load `EDOS.COM`. On DOS 2.5 and MyDOS
   it can also be your `DUP.SYS`.
3. Press **N** to pick your drive, then any command's key. **HELP** shows the version.

**Needs:** an Atari 400, 800, XL or XE with 48K and a disk drive, and MyDOS, SpartaDOS 3.x or DOS
2.5. Copy Files and Duplicate Disk need 130XE-style extended memory. Updating, the font and EDOS's
memory: [docs/SETUP.md](docs/SETUP.md).

## Building

```sh
pip install -r xl/requirements.txt   # py65, for the tests
make                                 # build/EDOS.COM and the disk images
make test                            # every test
```

On the Atari: `LOAD #D:EDOS.M65`, then `ASM ,,#D:EDOS.COM`. What `make` writes, MAC/65 on the
Atari, versions and releases: [docs/BUILDING.md](docs/BUILDING.md).

## Source

```
EDOS.M65       the main file: options, origin and the includes
EDOSMAIN.M65   start-up, the menu and Load Binary
EDOSCMD.M65    View, Analyze, Compare, Memory, New, Quit, Dir, Cartridge, Copy Files
EDOSDISK.M65   Duplicate, Erase, Initialize, Protect, Rename, Write EDOS, Save, Go To
EDOSSCRN.M65   the directory, the status lines, the title bar, the About lines
EDOSVARS.M65   variables, the menu and the messages
UTILS.M65      general routines; KEYS.M65 keys and typed lines; MACROS.M65 macros
SYSTEM.M65     constants and zero page
tools/         disks, screenshot and the tests;  xl/  the family's shared code
```

Every routine and macro: [docs/SOURCE.md](docs/SOURCE.md).

## Tests

- `make test`: the real `EDOS.COM` on an emulated 6502, every command, and the disk images.
- `tools/difftest.py OLD NEW`: 34 command runs on two builds, any change shown.
- `xl/tools/atari800/a8check.py`: the disk boots in atari800 and MAC/65 builds the same program.
- `TESTPLAN.TXT` on `EDOSTEST.ATR`: the checks on a real Atari.

More: [docs/TESTS.md](docs/TESTS.md).

## The story behind it

A DUP I began in a school notebook in the 1980s, finished on a 1200XL: [docs/STORY.md](docs/STORY.md).

## Licence

EDOS is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public License as published by the Free
Software Foundation, either version 2 of the License, or (at your option)
any later version. It is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [COPYING](COPYING).

Copyright (C) 2024-2026 AERA | Erez Yaary.

The disk images also carry SpartaDOS and the other DOS files they boot with; those stay under their
own authors' terms.

---

Part of **AERA** for Atari: [ECal](https://github.com/whomper/ECal) · [EContact](https://github.com/whomper/EContact) · [EMail](https://github.com/whomper/EMail) · [EFTP](https://github.com/whomper/EFTP) · [EHypView](https://github.com/whomper/EHypView) · [ClaudeST](https://github.com/whomper/ClaudeST) · [EWeb](https://github.com/whomper/EWeb) · [EUpdate](https://github.com/whomper/EUpdate) · 8-bit: [EDOS](https://github.com/whomper/EDOS) · [EFTP_XL](https://github.com/whomper/EFTP_XL) · Pi: [AERA-Gateway](https://github.com/whomper/AERA-Gateway)

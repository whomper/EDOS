# EDOS

<img src="docs/icon.png" width="96" align="right" alt="EDOS icon: a screen with EDOS's menu and a 5.25-inch disk">

EDOS puts every disk job on your Atari 8-bit on one screen, a key each, whatever DOS you boot. Copy a
whole disk in one pass, look inside any sector, and never wonder whether a key is about to erase
something.

**Highlights**

- **One menu for every disk job, on any DOS.** The same twenty commands on MyDOS, SpartaDOS or DOS
  2.5; on DOS 2.5 and MyDOS it can take the place of `DUP.SYS`.
- **Copy a whole disk in one pass.** With a 130XE's extra memory, Duplicate Disk reads the whole disk,
  then writes it: no swapping disks back and forth.
- **At your drive's top speed.** On a drive with a high-speed mode, such as a Happy or a US Doubler,
  copies run at that speed, whatever DOS you use.
- **Big files in one go.** Copy Files moves files of up to 256K through extended memory.
- **Hard to make mistakes with.** The border turns red before EDOS formats, copies onto or erases a
  disk, and ESC or BREAK at any question means no.
- **See inside anything.** Any file, disk sector or memory address, 128 bytes at a time in hex.
- **Load, save and jump.** Load and run a program (even one that loads over EDOS itself), save a
  memory range, compare two files, go to an address or the cartridge.
- **Tiny, and yours to change.** About 7K, with its MAC/65 sources on the disk; it assembles on the
  Atari.

![The EDOS 3.9 main menu: drives 1 and 2, HIGH speed and 512K of extended memory on the status line, and the twenty commands](EDOS.png)

What each command does, and the keys: [docs/COMMANDS.md](docs/COMMANDS.md).

## Getting started

Download from **[Releases](../../releases/latest)**:

| File | What it is |
|---|---|
| `EDOS.ATR` | a bootable SpartaDOS 3.2 disk with EDOS, its font and the MAC/65 sources |
| `EDOS.COM` | the program: a binary load file for any DOS |
| `AERA.FNT` | the AERA family's font; keep it next to `EDOS.COM` |
| `EDOSTEST.ATR` | a test disk with `TESTPLAN.TXT`, 54 checks for a real Atari |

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

On the Atari: `LOAD #D:EDOS.M65`, then `ASM ,,#D:EDOS.COM`. More: [docs/BUILDING.md](docs/BUILDING.md).

## Source

```
*.M65          EDOS's MAC/65 sources: EDOS.M65 is the main file, the rest its includes
tools/         the disks, the screenshot and the tests
xl/            the AERA family's shared code and tools
```

Every file, routine and macro: [docs/SOURCE.md](docs/SOURCE.md).

## Tests

`make test` runs the real `EDOS.COM` on an emulated 6502; releases are also checked in atari800 and on a
real 1200XL with two 1050 drives: [docs/TESTS.md](docs/TESTS.md).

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

Part of **AERA** for Atari: [ECal](https://github.com/whomper/ECal) · [EContact](https://github.com/whomper/EContact) · [EMail](https://github.com/whomper/EMail) · [EFTP](https://github.com/whomper/EFTP) · [EHypView](https://github.com/whomper/EHypView) · [ClaudeST](https://github.com/whomper/ClaudeST) · [EWeb](https://github.com/whomper/EWeb) · [EUpdate](https://github.com/whomper/EUpdate) · [EPDF](https://github.com/whomper/EPDF) · [EBackup](https://github.com/whomper/EBackup) · [EPlay](https://github.com/whomper/EPlay) · [EVideo](https://github.com/whomper/EVideo) · 8-bit: [EDOS](https://github.com/whomper/EDOS) · [EFTP_XL](https://github.com/whomper/EFTP_XL) · Gateway: [AERA-Gateway](https://github.com/whomper/AERA-Gateway)

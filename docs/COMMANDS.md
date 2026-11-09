# EDOS: the commands

What each command on the menu does, and the keys. Back to the [README](../README.md).

Press the key in inverse on the menu; **RETURN** shows the menu again, and **HELP** (or **?**) shows
the About lines: the version, the copyright and licence, and where EDOS lives. The status line at
the top shows the drives connected (the current one in inverse), **HIGH** when that drive runs at
high speed (**NORM** when not), and the extended memory (**XMEM**).

- **Dir D1-D8** (1 to 8) and **Files on Disk** (F): a two-column directory with the number of files
  and the free space. 1 to 8 list that drive whichever is current.
- **Copy Files** (C): copies one or more files from one disk to another. Name the files, then the
  target drive, or Y for the same drive and swap disks when asked. The copy goes through extended
  memory, so large files go in one pass. Without extended memory, or for a file longer than it
  (EDOS uses up to 256K), EDOS says **Not enough memory!**
- **Duplicate Disk** (D): copies a whole disk, sector by sector, through extended memory. It reads
  the current drive (**N** picks it): press Y to start. Once it is read, give the target drive, or
  put the target disk in the same drive and press Y. EDOS checks whether the target disk is
  formatted and has the source's density, and formats it if it needs to. The whole disk must fit in
  extended memory: 96K for single density, 144K for enhanced, 192K for double, so a 130XE's own 64K
  is not enough.
- **Erase Files** (E), **Protect Files** (P), **Unprotect Files** (U), **Rename Files** (R): one or
  more files at a time, with wildcards.
- **Initialize Disk** (I): formats a disk in single, enhanced or double density.
- **View File** (V), **Analyze Sector** (A), **Memory Status** (M): one viewer, 128 bytes a screen.
  View File starts at a position you give in hex, Analyze Sector at a sector number in decimal, and
  Memory Status at a hex address, under `MEMLO` and `MEMTOP` (**LOW** and **HIGH**). Sectors and
  memory go forwards (+) and backwards (-).
- **Load Binary** (L): asks whether to run the program, then loads it and runs it if you said so. A
  small loader in page 6 ($0600-$06FF) does the reading, so a program may load over EDOS itself, its
  screen or its font. If it does, EDOS hands RESET back to DOS and you end up in DOS; otherwise you
  come back to the menu. Loading stops before anything is written to page 6.
- **Save Binary** (S): saves a memory range, with a run address.
- **Byte Compare** (B): tells you whether two files are the same: the same length and the same
  bytes. It reads 4K of each file at a time, so one drive moves between them less.
- **Go To Address** (G): jumps to an address of one to four hex digits. **To Cartridge** (T): starts
  the cartridge, when there is one.
- **New Drive** (N): sets the current drive. Every command uses it unless you name another.
- **Write EDOS** (W): saves EDOS itself as `EDOS.COM` on the current drive: the program as it is in
  memory, without the check of `MEMLO` and `MEMTOP` that the release's file starts with.
- **Quit to DOS** (Q).

**ESC** (or **BREAK**) at any question or prompt is a "no": nothing is written, erased or changed,
what you typed is thrown away and you are back at the menu. During Duplicate Disk and Copy Files,
ESC stops the copy and EDOS says **Stopped**. Typed names and numbers take **DELETE BACK S**; the
arrow keys do nothing there. EDOS turns caps lock on before every key it reads, so names and hex
digits come in capitals.

File names follow the usual DOS rules: `D2:GAME.COM`, `2:GAME.COM`, `GAME.COM`, `D:GAME.COM`,
`*.COM`, `G*.*` and other wildcards. A drive number in the name works on that drive without changing
the current one; without one (`GAME.COM`, `D:GAME.COM`) the current drive is used.

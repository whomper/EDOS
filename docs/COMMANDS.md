# EDOS: the commands

What each command on the menu does, and the keys. Back to the [README](../README.md).

Press the key in inverse on the menu; **RETURN** shows the menu again, and **HELP** (or **?**) shows
the About lines: the version, the copyright and license, and where EDOS lives. The status line at
the top shows the drives connected (the current one in inverse), **HIGH** when that drive runs at
high speed (**NORM** when not), and the extended memory (**XMEM**).

- **Dir D1-D8** (1 to 8) and **Files on Disk** (F): a two-column directory with the number of files
  and the free space. 1 to 8 list that drive whichever is current.
- **Copy Files** (C): copies one or more files from one disk to another. Name the files, then the
  target drive (**Target drive # [1-8,Y-same]**), or Y for the same drive and swap disks when asked
  (**Insert Target [Y]**). The copy goes through extended memory, so large files go in one pass. Without extended memory, or for a file longer than it
  (EDOS uses up to 256K), EDOS says **Not enough memory!**
- **Duplicate Disk** (D): copies a whole disk, sector by sector, through extended memory. It reads
  the current drive (**N** picks it): press Y at **Read source [Y]?** to start. Once it is read,
  give the target drive, or put the target disk in the same drive and press Y. A line shows the
  job as it goes: **O:** Read, Write or Format, **D:** the density, **S:** the sector and **M:** the
  memory used. EDOS checks whether the target disk is formatted and has the source's density, and
  formats it if it needs to. The whole disk must fit in
  extended memory: 96K for single density, 144K for enhanced, 192K for double, so a 130XE's own 64K
  is not enough.
- **Erase Files** (E), **Protect Files** (P), **Unprotect Files** (U), **Rename Files** (R): one or
  more files at a time, with wildcards. Rename asks for the **Old File** and the **New File**.
- **Initialize Disk** (I): formats a disk in single, enhanced or double density (**1-Single,
  2-Enhance, 3-Double**), after **Formatting Dn, Are You Sure?**. An enhanced disk gets DOS 2.5's
  1010 free sectors.
- **View File** (V), **Analyze Sector** (A), **Memory Status** (M): one viewer, 128 bytes a screen,
  in hex and as characters. View File starts at a position you give in hex (**Start:**) and asks
  **View more [Y/N]?** until **Reached end of file**. Analyze Sector starts at a sector number in
  decimal (**Sector:**), and Memory Status at a hex address (**Address:**), under `MEMLO` and
  `MEMTOP` (**LOW** and **HIGH**); both go forwards (+) and backwards (-). A double-density sector
  holds 256 bytes and shows in two halves: + shows bytes 80-FF of the same sector first, then the
  next sector.
- **Load Binary** (L): asks whether to run the program, then loads it and runs it if you said so. A
  small loader in page 6 ($0600-$06FF) does the reading, so a program may load over EDOS itself, its
  screen or its font. If it does, EDOS hands RESET back to DOS and you end up in DOS; otherwise you
  come back to the menu. Loading stops before anything is written to page 6, with **Program loads
  over $0600-$06FF**. A file that isn't a binary load file gives **Not a binary file!**
- **Save Binary** (S): saves a memory range as a binary load file: **Start:**, **End:** and **Run:**
  in hex. Start and End take two to four digits, and End can't be below Start (else **Invalid
  address!**); leave Run empty for a file that doesn't run.
- **Byte Compare** (B): tells you whether two files (**File 1**, **File 2**) are the same: the same
  length and the same bytes (**Files are the same** or **Files are different**). It reads 4K of each
  file at a time, so one drive moves between them less.
- **Go To Address** (G): jumps to an address of one to four hex digits. **To Cartridge** (T): starts
  the cartridge, when there is one.
- **New Drive** (N): sets the current drive (**Drive #:**). Every command uses it unless you name
  another; a drive that isn't connected leaves the current one as it was.
- **Write EDOS** (W): saves EDOS itself as `EDOS.COM` on the current drive: the program as it is in
  memory, without the check of `MEMLO` and `MEMTOP` that the release's file starts with.
- **Quit to DOS** (Q).

**ESC** (or **BREAK**) at any question or prompt is a "no": nothing is written, erased or changed,
what you typed is thrown away and you are back at the menu. During Duplicate Disk and Copy Files,
ESC stops the copy and EDOS says **Stopped**. Typed names and numbers take **DELETE BACK S**; the
arrow keys do nothing there. EDOS turns caps lock on before every key it reads, so names and hex
digits come in capitals.

The screen's border turns green while Copy Files and Duplicate Disk read, and red before they
write. Initialize Disk, Erase Files, Rename Files and Write EDOS turn it red and ask **Are You
Sure?** first. A DOS or
drive error shows as **\* Error** with its number and what it means, and EDOS goes back to the
menu.

File names follow the usual DOS rules: `D2:GAME.COM`, `2:GAME.COM`, `GAME.COM`, `D:GAME.COM`,
`*.COM`, `G*.*` and other wildcards. A drive number in the name works on that drive without changing
the current one; without one (`GAME.COM`, `D:GAME.COM`) the current drive is used.

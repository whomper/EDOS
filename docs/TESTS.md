# EDOS: the tests

Back to the [README](../README.md).

EDOS is tested at three levels: on the emulated 6502 (every command, on every push), in atari800
with the real MAC/65 before each release, and on a real Atari: a 1200XL with two 1050 drives, where
EDOS is used every day and `TESTPLAN.TXT` is followed. Each release's notes say which real-Atari
checks are still to be run. 3.9 passed `TESTPLAN.TXT` 49-52 (CAPS, HIGH, Initialize in each density, a
double-density disk) there on 22 Dec 2026; the 1050 items listed as open after 3.8 are closed.

The tests run the real `EDOS.COM` on the family's emulated Atari (`xl/tools/a8sim`, on
[py65](https://github.com/mnaberez/py65)) with 256K of banked memory, and EDOS's own simulated DOS
(files on D1: and D2:), simulated disk drive and scripted keys and lines (`tools/difftest.py`):

```
make test                          # runs them all, and xl/'s own
python3 tools/test_commands.py     # every menu command, the menu keys, start-up, RESET and the
                                   # exits (Quit, Cartridge, Go To): files written, memory loaded,
                                   # sectors copied, screen text and where control goes
python3 tools/test_edos.py         # routines: conversions, error texts, the disk copy loop in
                                   # every density, fast SIO loading, the memory layout
python3 tools/test_sources.py      # the sources as git and MAC/65 need them
python3 tools/test_sparta.py       # the disk images: files read back, fsck, the sources on the
                                   # disk assemble to EDOS.COM
python3 tools/difftest.py OLD NEW  # 34 command runs on two builds: any change in the screens,
                                   # CIO and SIO calls, files or memory
```

`difftest.py` is how every size reduction was checked to change nothing. GitHub Actions runs the build
and the tests on every push; only releases are published. Before a release, `xl/tools/atari800/`
runs the disk in atari800 (with its own OS ROM, so no Atari ROMs are needed): `a8check.py start`
boots `EDOS.ATR` and starts EDOS, and `a8check.py mac65` has the real MAC/65 1.01 assemble the disk's
sources (the cartridge image is kept out of git) to the same bytes as `EDOS.COM`. On a real Atari,
boot `EDOSTEST.ATR` and follow `TESTPLAN.TXT` (`TYPE TESTPLAN.TXT`).

## The disks the tests use

| Where | Disk | What is on it |
|---|---|---|
| emulated 6502, Duplicate Disk | full disks in all three densities: 720 sectors of 128 bytes, 1,040 of 128, 720 of 256 | a pattern in every sector, checked on the copy sector by sector |
| emulated 6502, Copy Files, Compare, Files on Disk | EDOS's simulated DOS on D1: and D2: | a handful of files per test, up to 20,000 bytes (`BIG.DAT`) and 16K exactly (`K16.DAT`) |
| emulated 6502, Copy Files and Files on Disk | a full disk in each density (`difftest.FULL`): 63 of DOS 2's 64 directory entries, about 95% of the data space | mixed sizes, three large files (30%, 15% and 8% of the disk) and 60 small ones: 84K single, 120K enhanced, 170K double, the largest 25K, 36K and 51K |
| atari800 and the real Atari | `EDOS.ATR`, `EDOSTEST.ATR`: SpartaDOS 3.2, 720 sectors of 256 bytes (180K) | EDOS, its font, the sources and utilities; the test disk adds the test files and `TESTPLAN.TXT` |


## Timings

`python3 tools/timings.py OLD/build build` is the release gate's speed check: the disk jobs a user
waits for, run as `difftest.py` runs them, on the last release's build and the candidate's. For each
job it counts the 6502 cycles EDOS itself spends (the simulated DOS and drive take none) and its CIO
and SIO calls (each one a DOS or drive round trip on the Atari). It fails when the candidate needs
more of either. The baseline, 3.9:

| Job | Cycles | CIO and SIO calls |
|---|---:|---:|
| Copy Files, 20,000 bytes, D1 to D2 | 12,957 | 43 |
| Copy Files, all of BASE, D1 to D2 | 25,815 | 71 |
| Duplicate Disk, single density | 975,223 | 4,341 |
| Duplicate Disk, enhanced density | 1,413,675 | 6,261 |
| Duplicate Disk, double density | 964,165 | 4,341 |
| Byte Compare, 20,000 bytes, the same | 417,860 | 42 |
| View File, two screens | 98,160 | 75 |
| Copy Files, a full single-density disk | 235,699 | 593 |
| Files on Disk, a full single-density disk | 63,503 | 105 |
| Copy Files, a full enhanced-density disk | 237,127 | 597 |
| Files on Disk, a full enhanced-density disk | 63,503 | 105 |
| Copy Files, a full double-density disk | 237,841 | 599 |
| Files on Disk, a full double-density disk | 63,503 | 105 |

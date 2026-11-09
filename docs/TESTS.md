# EDOS: the tests

Back to the [README](../README.md).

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

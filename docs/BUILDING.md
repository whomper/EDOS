# EDOS: building and releasing

Back to the [README](../README.md).

```sh
pip install -r xl/requirements.txt   # py65, for the tests
make                                 # assembles and makes the disk images
make test                            # and runs every test
```

| `make` writes | What it is |
|---|---|
| `build/EDOS.COM`, `EDOS.LST`, `EDOS.SYM` | the program, its listing and its symbols |
| `build/AERA.FNT` | the family's font, as `xl/font/AERA.FNT` has it: `EREZ.FNT` moved one pixel right so inverse letters show as blocks |
| `build/EDOS.ATR` | the EDOS disk: SpartaDOS 3.2 and the utilities from `tools/disk/BASE.ATR`, with `EDOS.COM`, `AERA.FNT` and the sources numbered and tokenised as MAC/65 saves them; `make` checks they assemble to the same `EDOS.COM` |
| `build/EDOSTEST.ATR` | the test disk |
| `build/EDOS-D2.ATR` | a DOS 2/MyDOS disk with `EDOS.COM` |
| `build/EDOS-BOOT.ATR` | a bootable DOS 2.5 or MyDOS disk with `EDOS.COM`, when you put that DOS's master disk at `tools/dos/DOS.ATR` (`EDOS_AS_DUP=1` also installs EDOS as `DUP.SYS`) |

`xl/tools/mac65.py`, the family's cross assembler (from AERA-Atari's `xl` branch, in `xl/`), takes
the MAC/65 syntax used here. Fed the February 2025 sources, it makes the same `EDOS.COM` that MAC/65
made then, byte for byte. `build/` is what the build
writes; it is never committed.

**On the Atari**, with the sources from `EDOS.ATR` on D1:

```
LOAD #D:EDOS.M65
ASM ,,#D:EDOS.COM
```

`EDOS.M65` holds only the list of includes; MAC/65 reads the rest from disk as it assembles, which
leaves about 20K for the symbol table. Always give the object file: a plain `ASM` writes the program
into memory at $1E00, where MAC/65 keeps its own work area. `ASM #D:EDOS.M65,,#D:EDOS.COM` works on
DOS 2.5 and MyDOS but not on SpartaDOS: MAC/65 1.01 rewinds the main file for its second pass with a
POINT that SpartaDOS rejects, and stops with `ERROR -` and no number.

**Versions and releases.** The version is the one in the title bar (`TTL2` in `EDOSVARS.M65`); every
source file's header and the About lines repeat it, and the build fails when they differ. To release: change them, add
`release-notes/vX.Y.md`, commit and push, then run the Release workflow (Actions > Release > Run
workflow, on main; the family's, from `xl/`), or push a tag `vX.Y` made with `git tag -a`. GitHub
Actions runs `make test` and `make dist`, checks the tag against `make version`, tags the commit and
publishes `EDOS.COM`, `AERA.FNT`, `EDOS.ATR` and `EDOSTEST.ATR` as a GitHub Release with the notes.
The Withdraw workflow marks a bad release as withdrawn. From then on, each push
to main that leaves `EDOS.COM` as released replaces that release's `EDOS.ATR` and `EDOSTEST.ATR` with
the new build, so the disk always carries the current sources; a changed program waits for the next
release. To try a fix on a real Atari, release it; if a release doesn't work, revert on main, release
the next number and say in the bad release's notes that it is withdrawn.

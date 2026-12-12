# EDOS: the sources

Back to the [README](../README.md).

```
EDOS.M65       the main file, the one MAC/65 loads: options, origin and the includes
EDOSMAIN.M65   start-up, the menu and Load Binary (with its page-6 loader)
EDOSCMD.M65    View, Analyze, Compare, Memory, New, Quit, Dir, Cartridge, Copy Files
EDOSDISK.M65   Duplicate, Erase, Initialize, Protect, Unprotect, Rename, Write EDOS, Save, Go To
EDOSSCRN.M65   the directory, the drive and status lines, the title bar, the About lines, the
               command table
EDOSVARS.M65   variables, the menu and the messages
UTILS.M65      general routines, usable in other programs (list below)
KEYS.M65       keys and typed lines: ESC and BREAK cancel
MACROS.M65     MAC/65 macros (list below)
SYSTEM.M65     EDOS's constants and zero page, $B0-$D3 (the OS's names are xl's AXEQU.M65)
tools/         disks, screenshot, the tests and their DOS and drive (on xl's a8sim)
xl/            the AERA family's shared tools and includes (tools/sync-xl.sh updates it); EDOS
               includes AXEQU, AXLOAD (the load check), AXRESET (RESET back into EDOS),
               AXFONT (AERA.FNT below the screen, again after RESET) and AXERR (the error texts)
release-notes/ what each release changed
```

In git the sources have no line numbers; on the disk they are numbered 10, 20, ... and tokenised as
MAC/65's SAVE writes them (`xl/tools/atari_src.py`, `mac65tok.py`). A file changed on the Atari comes
back with `python3 xl/tools/atari_src.py import FILE.M65 FILE.M65`. `xl/tools/sparta.py` and `atr.py`
read and write SpartaDOS, DOS 2 and MyDOS disk images.
`tools/screenshot.py EDOS.png` draws the README's menu picture by running `EDOS.COM` on the emulated 6502
(it needs Pillow).

**UTILS.M65**

| Routine | What it does |
|---|---|
| `DSPBIN`, `DRWHDR` | show up to 128 bytes from `BUF`, 8 a row, with their addresses; draw the header line |
| `DRAW` | draws a horizontal line in a special character |
| `RSTSCTCNT`, `INCSCTCNT` | reset and count up a four-digit decimal sector counter |
| `DTXMEM`, `BNK2DEC` | count the extended memory banks; show the count as text |
| `DTCDNS` | finds the density of the disk in a drive |
| `RESETFIO`, `READFIO` | forget the fast SIO code; read it from the drive into memory |
| `DOSIO`, `CALLSIO` | an SIO operation; the SIOV call, with the drive's fast SIO code when loaded |
| `WRTSCT` | writes one sector |
| `FXSCSZ` | sets the SIO sector size from the density and the sector number |
| `DOCIO`, `CLOSECHANNEL` | a CIO operation; close an IOCB |
| `DISKERR`, `ERRTXT` | handle an error and show its message; the text for a CIO error code (xl's `AXERRT`) |
| `INLINE` | points `RETADR` at the parameters after a `JSR` and returns past them |
| `GETCHR`, `GETKEY`, `GETTEXT`, `GETINP1`, `CHKESC` (in `KEYS.M65`) | read a key and show it, or not; read a line, key by key; a line into `INP1`; ESC or BREAK in a disk job |
| `GETADDR`, `INP2ADDR`, `A2HEX` | read an address; one to four hex digits in `INP1` to an address; one hex digit |
| `PRNTLN`, `PRNTDL`, `PRNTNL`, `PRNTNL2` | print text up to and with EOL; up to DEL; go down one line; two lines |
| `BIN2DEC` | `VALUE` to decimal text at A/Y: $FF → "255" |
| `DEC2HEX` | four decimal digits to a number: "1234" → $04D2 |
| `HEXOUT` | one byte to two hex digits at `FILE`,Y: $A0 → "A0" |
| `COPY`, `FILL` | copy text up to EOL; fill memory (used by `@CPYMEM` and `@FILLMEM`) |
| `HIDECURSOR`, `SHOWCURSOR`, `SETCOLRED` | hide and show the cursor; turn the border red |

**MACROS.M65**

| Macro | What it does |
|---|---|
| `@CPYMEM` | copies one buffer to another (with two parameters: `JSR COPY`) |
| `@FILLMEM` | fills memory with a character (`JSR FILL`) |
| `@PRNTLN` | calls `PRNTLN` or `PRNTDL` |
| `@DRAW`, `@DOSIO`, `@DOCIO` | call `DRAW`, `DOSIO` and `DOCIO` with their parameters |
| `@CLOSEIO` | closes an IOCB |
| `@INPRM` | sets where text input goes |
| `@SETSCT` | sets the sector number for an operation |
| `@POINT2TXT` | points `INDPTR` at a buffer |
| `@CHECURPOS`, `@RSTCURPOS` | keep the cursor position on the stack; put it back |
| `@HIDCUR`, `@SHWCUR` | hide and show the cursor |
| `@HIDCHR`, `@SHWCHR` | carry out control characters, or show them as characters |
| `@COLGRN`, `@COLRED`, `@COLDEF` | border green, red, or black |
| `@MKCAPS` | turns caps lock on |
| `@MKASCII`, `@RMASCII` | a digit to ASCII and back |
| `@SIOSNDOFF`, `@SIOSNDON` | turn the SIO beeps off and on |

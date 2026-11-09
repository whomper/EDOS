# EDOS: updating, the font and memory

Back to the [README](../README.md).

**To update**, take the new release's `EDOS.COM` and `AERA.FNT` in place of the old ones, or its
`EDOS.ATR`. EDOS has no settings to keep. A release's `EDOS.ATR` and `EDOSTEST.ATR` may be renewed
after it is out, with newer sources; its `EDOS.COM` stays the same.

EDOS loads `AERA.FNT`, the font every AERA program uses, as `D:AERA.FNT` when it starts: from D1 on
DOS 2.5, from the current drive and folder on SpartaDOS. Without it, or without room for it above
$8000, EDOS keeps the Atari's own font. Any 1,024-byte Atari character set saved as `AERA.FNT`
works.

**Needs:** an Atari 400, 800, XL or XE with 48K and a disk drive, and MyDOS, SpartaDOS 3.x or DOS
2.5. Copy Files and Duplicate Disk need 130XE-style extended memory ([the commands](COMMANDS.md)); the other commands
don't. EDOS runs at $1E00-$3FFF. It also needs free memory up to $8000: during copies the extended
memory banks appear at $4000-$7FFF, so the screen must be above them, and Byte Compare reads the
files into $4000-$4FFF and $6000-$6FFF. When DOS ends above $1E00 (`MEMLO`) or memory ends below $8000 (`MEMTOP`),
EDOS says so as it loads and goes back to DOS before anything is overwritten. Any 48K Atari has
room.

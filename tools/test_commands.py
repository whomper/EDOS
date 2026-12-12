#!/usr/bin/env python3
"""Functional tests: every EDOS menu command, run on the emulated 6502.

Each test starts EDOS code at a command (or at the menu prompt) with a fake
DOS (files on D1:/D2:), scripted keys and typed lines, and a fake disk
drive, then checks the actual result: files written, memory loaded, sectors
copied, text on screen, or where control went (cartridge, run address,
DOS). Uses build/EDOS.COM and build/EDOS.SYM.

    python3 tools/test_commands.py -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'xl', 'tools'))
from sim import Sim, PORTB  # noqa: E402
from difftest import World, Done, symbolizer, binfile, BRK, FULL  # noqa: E402

EOL = 0x9B
RTS = 0x60


class Drive(World):
    """World with drives D1/D2 present and per-call density answers."""

    def __init__(self, *a, densities=(), **k):
        super().__init__(*a, **k)
        self.densities = list(densities)
        self.sio_cmds = []

    def sio(self, sim):
        st = sim.sio_log[-1]
        self.sio_cmds.append((st['cmd'], st['unit'], st['sector']))
        if st['cmd'] == 0x53 and st['unit'] <= 2:
            d = self.densities.pop(0) if self.densities else 1
            sim.poke(0x02EA, {1: 0, 2: 0x80, 3: 0x20}[d], 0, 0, 0)
            return 1
        return super().sio(sim)


class Machine:
    def __init__(self, files=None, keys='', lines=(), numbks=16, densities=()):
        self.sim = s = Sim()
        self.w = Drive(s, files or {}, keys, list(lines), symbolizer(s), densities=densities)
        s.cio_handler = self.w.cio
        s.sio_handler = self.w.sio
        s.poke(s['DSKNUM'], 1)
        s.poke(s['NUMBKS'], numbks)
        s.poke(s['STKPTR'], 0xFD)
        self.hits = {}

    def __getitem__(self, name):
        return self.sim[name]

    def run(self, entry, stop=('GETCOM',), a=0, watch=(), max_steps=20_000_000):
        """Run from entry until the PC reaches a stop address (not the entry
        itself on step 0). Returns the name/address of the stop reached."""
        s, mpu = self.sim, self.sim.mpu
        stops = {(s[x] if isinstance(x, str) else x): x for x in stop}
        watch = {(s[x] if isinstance(x, str) else x) for x in watch}
        mpu.sp, mpu.a = 0xFD, a
        mpu.pc = s[entry] if isinstance(entry, str) else entry
        try:
            for step in range(max_steps):
                pc = mpu.pc
                if pc in watch:
                    self.hits[pc] = self.hits.get(pc, 0) + 1
                if pc in stops and step:
                    return stops[pc]
                if pc >= 0xD800 and s._trap():
                    continue
                mpu.step()
        except Done as e:
            raise AssertionError(f"needed more input: {e}")
        raise AssertionError(f"no stop reached from {entry}")

    def close_files(self):
        for x in list(self.w.open):
            self.w.dos(x, 0x0C, 0, 0, 0)

    @property
    def screen(self):
        return ''.join('\n' if c == EOL else chr(c & 0x7F) if 32 <= (c & 0x7F) < 127 else '~'
                       for c in self.w.screen)

    def file(self, drive, name):
        f = self.w.files.get(drive, {}).get(name)
        return bytes(f[0]) if f else None

    def mem(self, addr, n):
        return bytes(self.sim.mem[addr + k] for k in range(n))

    def opened(self):
        return [dict(t[1]).get('name') for t in self.w.trace
                if t[0] == 'CIO' and dict(t[1])['cmd'] == 3]


def segments(data):
    out, i = [], 0
    while i < len(data):
        if data[i:i + 2] == b'\xff\xff':
            i += 2
        s, e = data[i] | data[i + 1] << 8, data[i + 2] | data[i + 3] << 8
        out.append((s, data[i + 4:i + 5 + e - s]))
        i += 5 + e - s
    return out


INIT_CODE = bytes([0xA9, 0x5A, 0x8D, 0x00, 0x53, RTS])        # LDA #$5A / STA $5300 / RTS
PROG = binfile((0x5000, bytes(range(1, 101))), (0x5200, INIT_CODE),
               run=0x5000, init=(0x5200, 0x5200))
NORUN = binfile((0x5000, b'ABCDEF'))
TEXT = b'HELLO WORLD 0123456789\x9b' * 20
BIG = bytes((i * 7) & 0xFF for i in range(20000))


def files(**extra):
    d = {1: {'PROG.COM': PROG, 'NORUN.COM': NORUN, 'TEXT.TXT': TEXT, 'BIG.DAT': BIG,
             'PROG2.COM': PROG}, 2: {'OTHER.DAT': b'xyz'}}
    for k, v in extra.items():
        d.setdefault(1, {})[k.replace('_', '.')] = v
    return d


class TestMenu(unittest.TestCase):
    KEYS = {'F': 'COMDIR', 'T': 'COMCAR', 'C': 'COMCPY', 'D': 'COMDUP', 'E': 'COMERA',
            'I': 'COMINI', 'V': 'COMVIE', 'A': 'COMANA', 'P': 'COMPRC', 'U': 'COMUNP',
            'R': 'COMREN', 'S': 'COMSAV', 'L': 'COMLOA', 'G': 'COMGOT', 'N': 'COMNEW',
            'M': 'COMMEM', 'B': 'COMCMP', 'W': 'COMWRT', 'Q': 'COMQIT', '\x9b': 'GOMENU',
            '?': 'COMHLP'}

    def test_every_menu_key_dispatches(self):
        for key, target in self.KEYS.items():
            m = Machine(keys=key)
            self.assertEqual(m.run('GETCOM', stop=list(self.KEYS.values())), target, repr(key))

    def test_title_bars(self):
        # the dispatcher prints the menu label in inverse capitals
        names = {'F': 'FILES ON DISK', 'T': 'TO CARTRIDGE', 'C': 'COPY FILES',
                 'D': 'DUPLICATE DISK', 'E': 'ERASE FILES', 'I': 'INITIALIZE DISK',
                 'V': 'VIEW FILE', 'A': 'ANALYZE SECTOR', 'P': 'PROTECT FILES',
                 'U': 'UNPROTECT FILES', 'R': 'RENAME FILES', 'S': 'SAVE BINARY',
                 'L': 'LOAD BINARY', 'G': 'GO TO ADDRESS', 'N': 'NEW DRIVE',
                 'M': 'MEMORY STATUS', 'B': 'BYTE COMPARE', 'W': 'WRITE EDOS'}
        for key, name in names.items():
            m = Machine(keys=key)
            m.run('GETCOM', stop=[self.KEYS[key]])
            bar = bytes([0x9C]) + bytes(ord(c) | 0x80 for c in f' {name} ') + bytes([0x9B])
            self.assertTrue(m.w.screen.endswith(bar), (key, m.w.screen[-24:]))
        for key in ('Q', '\x9b'):                      # no title bar
            m = Machine(keys=key)
            m.run('GETCOM', stop=[self.KEYS[key]])
            self.assertNotIn(0x9C, m.w.screen[-24:].rstrip(b'\x9b'), repr(key))

    def test_digits_list_that_drive(self):
        for d in '12345678':
            m = Machine(keys=d)
            self.assertEqual(m.run('GETCOM', stop=['COMDIG']), 'COMDIG')

    def test_unknown_key_is_ignored(self):
        m = Machine(keys='Z')
        self.assertEqual(m.run('GETCOM', stop=['GETCOM'] + list(self.KEYS.values())), 'GETCOM')

    def test_menu_screen(self):
        m = Machine()
        m.run('GOMENU')
        for text in ('EDOS 3.8', 'Dir D1-D8', 'Write EDOS', 'Copy Files', 'Duplicate Disk',
                     'Quit to DOS', 'XMEM:'):
            self.assertIn(text, m.screen)
        self.assertIn('(C) AERA 2026', m.screen)

    def test_help_key(self):
        # the OS sets HELPFG ($02DC); K: never returns HELP as a key
        m = Machine()
        m.sim.poke(0x02FC, 0xFF)                      # CH: no key
        m.sim.poke(0x11, 0xFF)                        # BRKKEY: no BREAK
        self.assertEqual(m.run('GETCOM', stop=['GETCOM_W']), 'GETCOM_W')
        m.sim.poke(0x02DC, 0x11)                      # HELP pressed
        self.assertEqual(m.run('GETCOM_W', stop=['NLMENU', 'GETCHR']), 'NLMENU')
        self.assertIn('Copyright (C) 2026 AERA | Erez Yaary', m.screen)
        self.assertEqual(m.sim.peek(0x02DC), 0)

    def test_help_during_a_command_is_forgotten(self):
        m = Machine(keys='Q')
        m.sim.poke(0x02DC, 0x11)                      # pressed before the prompt
        self.assertEqual(m.run('GETCOM', stop=['COMHLP', 'COMQIT']), 'COMQIT')

    def test_break_at_the_prompt_goes_to_k(self):
        m = Machine()
        m.sim.poke(0x02FC, 0xFF)
        m.sim.poke(0x11, 0)                           # BREAK: K: reports it
        self.assertEqual(m.run('GETCOM', stop=['GETCOM_K', 'COMHLP']), 'GETCOM_K')

    def test_about(self):
        # ? (HELP) at the menu: the About lines (guidelines 1.4)
        m = Machine(keys='?')
        m.run('GETCOM', stop=['NLMENU'])
        self.assertIn('Select Item (RETURN menu, ? About): ?', m.screen)
        self.assertIn('EDOS 3.8\nDisk utility for Atari 8-bit DOS\n'
                      'Copyright (C) 2026 AERA | Erez Yaary\nGPL-2.0-or-later\n'
                      'github.com/whomper/EDOS\n', m.screen)


class TestDirectory(unittest.TestCase):
    def test_lists_default_drive(self):
        m = Machine(files(), lines=[''])
        m.run('COMDIR')
        self.assertEqual(m.opened(), ['D1:*.*'])
        for n in ('PROG', 'TEXT', 'BIG', 'FREE SECTORS', 'Number of files: 5'):
            self.assertIn(n, m.screen)

    def test_digit_key_lists_other_drive(self):
        m = Machine(files(), keys='2')
        m.run('GETCOM', stop=['GETCOM'])          # GETCOM -> COMDIG -> listing -> GETCOM
        self.assertIn('D2:*.*', m.opened())
        self.assertIn('OTHER', m.screen)
        self.assertNotIn('PROG', m.screen)

    def test_pattern(self):
        m = Machine(files(), lines=['*.COM'])
        m.run('COMDIR')
        self.assertIn('PROG', m.screen)
        self.assertNotIn('TEXT', m.screen)


class TestLoadBinary(unittest.TestCase):
    def test_loads_segments_and_calls_init(self):
        m = Machine(files(), lines=['PROG.COM'], keys='N')
        m.run('COMLOA')
        self.assertEqual(m.mem(0x5000, 100), bytes(range(1, 101)))
        self.assertEqual(m.mem(0x5300, 1), b'\x5a', "INITAD routine not called")
        self.assertIn('Run Program', m.screen)

    def test_run_jumps_to_runad(self):
        m = Machine(files(), lines=['PROG.COM'], keys='Y')
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0x5000]), 0x5000)

    def test_no_run_address_back_to_menu(self):
        # asked before loading: EDOS may be gone afterwards
        m = Machine(files(), lines=['NORUN.COM'], keys='Y')
        self.assertEqual(m.run('COMLOA'), 'GETCOM')
        self.assertEqual(m.mem(0x5000, 6), b'ABCDEF')
        self.assertIn('Run Program', m.screen)

    def test_over_edos_runs_with_reset_to_dos(self):
        # a program built for EDOS's own memory loads whole and runs
        code = bytes((i * 3) & 0xFF for i in range(0x2100))       # $2000-$40FF
        m = Machine(files(OVER_COM=binfile((0x2000, code), run=0x40F0)), lines=['OVER.COM'],
                    keys='Y')                     # run above EDOS: $2000 is EDOS code too
        s = m.sim
        s.poke_word(s['AXDOSI'], 0x1234)               # DOS's own DOSINI
        s.poke_word(0x0C, s['AXINIT'])                # EDOS hooked in
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0x40F0]), 0x40F0)
        self.assertEqual(m.mem(0x2000, 0x2100), code)                # BUF ($3F00) too
        self.assertEqual(s.word(0x0C), 0x1234)
        self.assertEqual(s.peek(0x02F4), 0xE0)       # ROM font

    def test_over_edos_without_run_exits_to_dos(self):
        m = Machine(files(OVER_COM=binfile((0x3000, b'\x55' * 0x200), run=0x3000)),
                    lines=['OVER.COM'], keys='N')
        m.sim.poke_word(0x0A, 0xA100)                 # DOSVEC
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0xA100]), 0xA100)
        self.assertEqual(m.mem(0x3000, 0x200), b'\x55' * 0x200)

    def test_over_loader_page_refused(self):
        m = Machine(files(P6_COM=binfile((0x0680, b'\xEA' * 4), run=0x0680)),
                    lines=['P6.COM'], keys='Y')
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0x0680]), 'GETCOM')
        self.assertIn('loads over $0600-$06FF', m.screen)

    def test_init_segment_in_edos_memory(self):
        # INIT code inside EDOS's area runs; the program after it too
        init = bytes([0xA9, 0x77, 0x8D, 0x00, 0x53, RTS])         # LDA #$77 / STA $5300 / RTS
        f = binfile((0x2400, init), (0x5000, b'XY'), run=0x5000, init=(0x2400, 0x2400))
        m = Machine(files(I_COM=f), lines=['I.COM'], keys='Y')
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0x5000]), 0x5000)
        self.assertEqual(m.mem(0x5300, 1), b'\x77')
        self.assertEqual(m.mem(0x5000, 2), b'XY')

    def test_not_binary(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='N')
        m.run('COMLOA')
        self.assertIn('Not a binary file', m.screen)

    def test_missing_file_error(self):
        m = Machine(files(), lines=['NOPE.COM'], keys='N')
        for a in range(m['BUF'], m['BUF'] + 0x100):    # leftovers must not show
            m.sim.poke(a, ord('#'))
        m.run('COMLOA')
        self.assertIn('* Error 170 File not found', m.screen)


class TestSaveBinary(unittest.TestCase):
    def setUp(self):
        self.data = bytes((i * 5 + 3) & 0xFF for i in range(256))

    def save(self, lines):
        m = Machine(files(), lines=lines)
        m.sim.poke(0x5000, *self.data)
        m.run('COMSAV')
        m.close_files()
        return m

    def test_exact_file_with_run_address(self):
        m = self.save(['OUT.COM', '5000', '50FF', '5000'])
        self.assertEqual(m.file(1, 'OUT.COM'),
                         b'\xff\xff\x00\x50\xff\x50' + self.data + b'\xe0\x02\xe1\x02\x00\x50')

    def test_no_run_address(self):
        m = self.save(['OUT.COM', '5010', '501F', ''])
        self.assertEqual(m.file(1, 'OUT.COM'), b'\xff\xff\x10\x50\x1f\x50' + self.data[16:32])

    def test_rejects_end_before_start(self):
        m = self.save(['OUT.COM', '50FF', '5000', ''])
        self.assertIn('Invalid address', m.screen)
        self.assertIsNone(m.file(1, 'OUT.COM'))

    def test_saved_file_loads_back(self):
        m = self.save(['OUT.COM', '5000', '50FF', ''])
        m2 = Machine({1: {'OUT.COM': m.file(1, 'OUT.COM')}}, lines=['OUT.COM'], keys='N')
        m2.run('COMLOA')
        self.assertEqual(m2.mem(0x5000, 256), self.data)


class TestWriteEdos(unittest.TestCase):
    def test_writes_loadable_copy_of_itself(self):
        m = Machine(files(), keys='Y')
        m.run('COMWRT')
        m.close_files()
        data = m.file(1, 'EDOS.COM')
        self.assertIsNotNone(data, "EDOS.COM not written")
        segs = segments(data)
        self.assertEqual(len(segs), 2)
        (start, body), (runad, vec) = segs
        self.assertEqual(start, m['START_PROG'])
        self.assertEqual(start + len(body), m['END_PROG'], "must end at END_PROG-1")
        self.assertEqual(body, m.mem(start, len(body)))
        self.assertEqual(runad, 0x02E0)
        self.assertEqual(vec[0] | vec[1] << 8, m['PRE_START'])

    def test_no_does_not_write(self):
        m = Machine(files(), keys='N')
        m.run('COMWRT')
        m.close_files()
        self.assertIsNone(m.file(1, 'EDOS.COM'))


class TestCopyFiles(unittest.TestCase):
    def test_wildcard_copy_to_d2(self):
        m = Machine(files(), lines=['D1:*.*'], keys='2')
        m.run('COMCPY')
        m.close_files()
        for n in ('PROG.COM', 'TEXT.TXT', 'BIG.DAT', 'NORUN.COM'):
            self.assertEqual(m.file(2, n), m.file(1, n), n)

    def test_empty_and_16k_files_copy_exactly(self):
        # the last PUT had length 0, and CIO then writes the byte in A
        f = files()
        f[1].update({'EMPTY.DAT': b'', 'K16.DAT': bytes(range(256)) * 64})
        for n in ('EMPTY.DAT', 'K16.DAT'):
            m = Machine(f, lines=['D1:' + n], keys='2')
            m.run('COMCPY', max_steps=60_000_000)
            m.close_files()
            self.assertEqual(m.file(2, n), f[1][n], n)

    def test_same_drive_prompts_for_swaps(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='YYY')
        m.run('COMCPY')
        self.assertIn('Insert Target', m.screen)
        self.assertIn('Read source', m.screen)

    def test_same_drive_abort_at_swap(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='YN')
        m.run('COMCPY')
        self.assertIn('Insert Target', m.screen)
        self.assertNotIn('Read source', m.screen)

    def test_needs_extended_memory(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='2', numbks=0)
        m.run('COMCPY')
        m.close_files()
        self.assertIn('Not enough memory', m.screen)
        self.assertIsNone(m.file(2, 'TEXT.TXT'))

    def test_file_larger_than_banks(self):
        m = Machine(files(), lines=['BIG.DAT'], keys='2', numbks=1)
        m.run('COMCPY')
        m.close_files()
        self.assertIn('Not enough memory', m.screen)
        self.assertIsNone(m.file(2, 'BIG.DAT'))
        self.assertEqual(m.sim.peek(PORTB), m.sim.peek(m['BANKS']))


class TestCompare(unittest.TestCase):
    def check(self, a, b, expect, more=None):
        f = files()
        f[1].update(more or {})
        m = Machine(f, lines=[a, b])
        m.run('COMCMP', max_steps=60_000_000)
        self.assertIn(expect, m.screen)

    def test_same(self):
        self.check('PROG.COM', 'PROG2.COM', 'Files are the same')

    def test_different(self):
        self.check('PROG.COM', 'NORUN.COM', 'Files are different')

    def test_different_length(self):
        self.check('TEXT.TXT', 'BIG.DAT', 'Files are different')

    def test_a_file_and_a_longer_copy_differ(self):
        # 3.2 compared only the bytes both had: the same
        long = {'LONG.TXT': TEXT + b'MORE'}
        self.check('TEXT.TXT', 'LONG.TXT', 'Files are different', long)
        self.check('LONG.TXT', 'TEXT.TXT', 'Files are different', long)
        self.check('A.DAT', 'B.DAT', 'Files are different', {'A.DAT': bytes(255), 'B.DAT': bytes(256)})

    def test_same_at_block_ends_and_empty(self):
        self.check('A.DAT', 'B.DAT', 'Files are the same', {'A.DAT': bytes(255), 'B.DAT': bytes(255)})
        self.check('A.DAT', 'B.DAT', 'Files are the same', {'A.DAT': b'', 'B.DAT': b''})
        self.check('BIG.DAT', 'BIG.DAT', 'Files are the same')

    def test_last_byte_differs(self):
        self.check('BIG.DAT', 'B.DAT', 'Files are different', {'B.DAT': BIG[:-1] + bytes([BIG[-1] ^ 1])})

    def test_4k_blocks(self):
        # 3.8 reads 4K of each file at a time: the 4K edges, a byte
        # differing in any page of a block, and the bytes the buffers
        # held before (different in each) not compared
        k4 = BIG[:4096]
        for a, b, expect in (
                (k4, k4, 'the same'), (k4 + b'X', k4 + b'X', 'the same'), (BIG[:8192], BIG[:8192], 'the same'),
                (k4, k4 + b'X', 'different'), (k4 + b'X', k4, 'different'),
                (k4, k4[:-1], 'different'), (b'A', b'B', 'different'),
                (BIG[:4096 + 300], BIG[:4096 + 299] + b'?', 'different')):
            self.check('A.DAT', 'B.DAT', f'Files are {expect}', {'A.DAT': a, 'B.DAT': b})
        for at in (0, 255, 256, 1000, 4095, 4096, 8191, 12345):
            b = bytearray(BIG)
            b[at] ^= 0x40
            self.check('BIG.DAT', 'B.DAT', 'Files are different', {'B.DAT': bytes(b)})

    def test_old_buffer_bytes_not_compared(self):
        f = files()
        f[1].update({'A.DAT': b'SAME', 'B.DAT': b'SAME'})
        m = Machine(f, lines=['A.DAT', 'B.DAT'])
        for i in range(0x1000):
            m.sim.poke(0x4000 + i, 0x11)
            m.sim.poke(0x6000 + i, 0x22)
        m.run('COMCMP', max_steps=60_000_000)
        self.assertIn('Files are the same', m.screen)

    def test_reads_4k_at_a_time(self):
        f = files()
        m = Machine(f, lines=['BIG.DAT', 'BIG.DAT'])
        m.run('COMCMP', max_steps=60_000_000)
        gets = [c['len'] for c in (dict(t[1]) for t in m.w.trace if t[0] == 'CIO')
                if c['cmd'] == 7 and c['iocb'] in (0x20, 0x30)]
        # 20000 bytes: four full blocks, a short one, then none: 6 of each
        self.assertEqual(gets, [4096] * 12)


class TestFileCommands(unittest.TestCase):
    def test_erase(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='Y')
        m.run('COMERA')
        self.assertIsNone(m.file(1, 'TEXT.TXT'))

    def test_erase_cancel(self):
        m = Machine(files(), lines=['TEXT.TXT'], keys='N')
        m.run('COMERA')
        self.assertIsNotNone(m.file(1, 'TEXT.TXT'))

    def test_rename(self):
        m = Machine(files(), lines=['TEXT.TXT', 'NEW.TXT'], keys='Y')
        m.run('COMREN')
        self.assertIsNone(m.file(1, 'TEXT.TXT'))
        self.assertEqual(m.file(1, 'NEW.TXT'), TEXT)

    def test_files_on_disk_keeps_the_rename_prompt(self):
        # the count went over NUMF's EOL and on into RENO ("Old File: ")
        m = Machine(files(), lines=['', 'TEXT.TXT', 'NEW.TXT'], keys='Y')
        m.run('COMDIR')
        self.assertRegex(m.screen, r'Number of files: \d+')
        m.run('COMREN')
        self.assertIn('Old File: ', m.screen)
        self.assertEqual(m.file(1, 'NEW.TXT'), TEXT)

    def test_file_specs(self):
        # "D:" was taken for "n:" and got a D in front: DD:TEXT.TXT
        for spec, want in (('D:TEXT.TXT', 'D1:TEXT.TXT'), ('D1:TEXT.TXT', 'D1:TEXT.TXT'),
                           ('1:TEXT.TXT', 'D1:TEXT.TXT'), ('TEXT.TXT', 'D1:TEXT.TXT'),
                           ('D:', 'D1:*.*'), ('2:', 'D2:*.*'), ('', 'D1:*.*')):
            m = Machine(files(), lines=[spec])
            m.run('COMDIR')                           # Files on Disk opens it
            self.assertEqual(m.opened(), [want], spec)

    def test_protect_unprotect(self):
        m = Machine(files(), lines=['PROG*.COM'])
        m.run('COMPRC')
        self.assertTrue(m.w.files[1]['PROG.COM'][1] and m.w.files[1]['PROG2.COM'][1])
        m.w.lines = ['PROG.COM']
        m.run('COMUNP')
        self.assertFalse(m.w.files[1]['PROG.COM'][1])
        self.assertTrue(m.w.files[1]['PROG2.COM'][1])


class TestViewers(unittest.TestCase):
    def test_view_file_at_offset(self):
        m = Machine(files(), lines=['TEXT.TXT', '0010'], keys='N')
        m.run('COMVIE')
        row = ' '.join(f"{b:02X}" for b in TEXT[16:24])
        self.assertIn('0010-' + row, m.screen)

    def test_view_more(self):
        m = Machine(files(), lines=['TEXT.TXT', '0000'], keys='YN')
        m.run('COMVIE')
        self.assertIn('0080-' + ' '.join(f"{b:02X}" for b in TEXT[128:136]), m.screen)

    def test_memory_view_and_paging(self):
        m = Machine(lines=['5000'], keys='+N')
        m.sim.poke(0x5000, *range(256))
        m.run('COMMEM')
        self.assertIn('5000-00 01 02 03 04 05 06 07', m.screen)
        self.assertIn('5080-80 81 82 83 84 85 86 87', m.screen)

    def test_view_more_at_end_of_file(self):
        # a file of exactly 128 bytes: "View more" Y used to show the
        # same block again as 0080-00FF
        m = Machine(files(EXACT_BIN=bytes(range(128))), lines=['EXACT.BIN', '0000'], keys='YN')
        m.run('COMVIE')
        rows = [l for l in m.screen.split('\n') if l[:2] == '00']
        self.assertEqual(len(rows), 16)
        self.assertIn('Reached end of file', m.screen)

    def test_memory_shows_full_block_after_compare(self):
        m = Machine(lines=['5000'], keys='N')
        m.sim.poke(0x5000, *range(256))
        m.sim.poke(m['BYTRD'], 20)                     # as Byte Compare leaves it
        m.run('COMMEM')
        rows = [l for l in m.screen.split('\n') if l[:2] == '50']
        self.assertEqual(len(rows), 16)
        self.assertTrue(rows[-1].startswith('5078-78 79 7A 7B 7C 7D 7E 7F'))

    def test_analyze_sector_navigation(self):
        m = Machine(lines=['10'], keys='+-N')
        m.run('COMANA')
        reads = [sec for cmd, unit, sec in m.w.sio_cmds if cmd == 0x52 and sec != 0x10]
        self.assertEqual(reads, [10, 11, 10])
        # whole line: 2.9 printed past SECT's overwritten EOL into other texts
        lines = [l for l in m.screen.split('\n') if 'Sector:' in l][1:]   # [0]: the prompt
        self.assertEqual(lines, ['Sector: 10  ', 'Sector: 11  ', 'Sector: 10  '])

    def test_analyze_double_sector_in_halves(self):
        # a 256-byte sector: + shows bytes $80-$FF first, then the next
        # sector; - the previous sector. Up to 3.8 only bytes 0-$7F showed
        # (found on the 1050)
        m = Machine(lines=['10'], keys='++-+-N', densities=[3])
        m.run('COMANA')
        reads = [sec for cmd, unit, sec in m.w.sio_cmds if cmd == 0x52 and sec != 0x10]
        self.assertEqual(reads, [10, 11, 10, 9])
        rows = [l for l in m.screen.split('\n') if l[:4] in ('0000', '0080', '00F8', '0078')]
        byte = lambda sec, i: f'{(sec * 7 + i * 13) & 0xFF:02X}'
        firsts = [r for r in rows if r.startswith('0000-')]
        seconds = [r for r in rows if r.startswith('0080-')]
        self.assertEqual([r[5:7] for r in firsts], [byte(10, 0), byte(11, 0), byte(10, 0), byte(9, 0)])
        self.assertEqual([r[5:7] for r in seconds], [byte(10, 0x80), byte(10, 0x80)])
        self.assertTrue(any(r.startswith('00F8-' + byte(10, 0xF8)) for r in rows))

    def test_analyze_single_sector_plus_is_next(self):
        m = Machine(lines=['10'], keys='+N', densities=[1])
        m.run('COMANA')
        reads = [sec for cmd, unit, sec in m.w.sio_cmds if cmd == 0x52 and sec != 0x10]
        self.assertEqual(reads, [10, 11])
        self.assertNotIn('0080-', m.screen)

    def test_analyze_sector_1000_keeps_numbks(self):
        # BIN2DEC wrote "1000" (count, 4 digits, EOL) into SCTR's 5 bytes:
        # the EOL went into NUMBKS, the banks Copy Files and Duplicate use
        m = Machine(lines=['1000'], keys='N', densities=[2])
        m.run('COMANA')
        self.assertEqual(m.sim.peek(m['NUMBKS']), 16)
        self.assertIn('Sector: 1000', m.screen)


class TestFullDisks(unittest.TestCase):
    """Disks as a user's would be: 63 files of mixed sizes, about 95% full,
    in each density (difftest.FULL)."""

    def test_copy_a_full_disk(self):
        for density, disk in FULL.items():
            m = Machine({1: dict(disk)},
                        lines=['D1:*.*'], keys='2')
            m.run('COMCPY', max_steps=200_000_000)
            got = {n: m.file(2, n) for n in disk}
            self.assertEqual([n for n in disk if got[n] != disk[n]], [], density)

    def test_files_on_disk_lists_a_full_disk(self):
        for density, disk in FULL.items():
            m = Machine({1: dict(disk)}, lines=[''])
            m.run('COMDIR', max_steps=60_000_000)
            self.assertIn(f'Number of files: {len(disk)}', m.screen, density)
            for n in disk:
                self.assertIn(n.split('.')[0], m.screen, (density, n))


class TestDisk(unittest.TestCase):
    def test_duplicate_same_drive_all_sectors(self):
        for density, count, size in ((1, 720, 128), (3, 720, 256)):
            m = Machine(keys='YY', densities=[density, density])
            m.run('COMDUP', max_steps=60_000_000)
            written = {s: d for (u, s), d in m.w.disk.items()}
            self.assertEqual(sorted(written), list(range(1, count + 1)), density)
            bad = [s for s, d in written.items()
                   if d != bytes((s * 7 + i * 13) & 0xFF for i in range(len(d)))]
            self.assertEqual(bad, [], density)

    def test_duplicate_formats_on_density_mismatch(self):
        m = Machine(keys='YY', densities=[1, 3])
        m.run('COMDUP', max_steps=60_000_000)
        cios = [dict(t[1])['cmd'] for t in m.w.trace if t[0] == 'CIO']
        self.assertIn(0xFE, cios, "target not formatted")

    def test_duplicate_needs_memory(self):
        m = Machine(keys='YY', numbks=4, densities=[1])
        m.run('COMDUP')
        self.assertIn('Not enough memory', m.screen)

    def test_initialize_single(self):
        m = Machine(files(), keys='1Y')
        m.run('COMINI')
        self.assertIn(0x4F, [c for c, u, s in m.w.sio_cmds])           # PERCOM written
        self.assertIn(0xFE, [dict(t[1])['cmd'] for t in m.w.trace if t[0] == 'CIO'])
        self.assertEqual(m.w.files[1], {})

    def test_initialize_enhanced(self):
        m = Machine(keys='2Y')
        m.run('COMINI')
        cmds = [(c, s) for c, u, s in m.w.sio_cmds]
        self.assertIn(0x22, [c for c, s in cmds])
        self.assertIn((0x57, 360), cmds)                                 # VTOC
        self.assertIn((0x57, 1024), cmds)                                # VTOC2
        # DOS 2.5's VTOC: 1010 sectors; bytes 3-4 count the free ones
        # below 720 only (707, at most 707), VTOC2 bytes 122-123 the other
        # 303. Its bitmap (bytes 10-99) has sectors 0-3 and 360-368 in
        # use. Up to 3.8 bytes 3-4 said 1010 (SpartaDOS showed 010 FREE
        # SECTORS). Byte 99 (712-719) used to be left as the format reply
        # had it
        vtoc = m.w.disk[(1, 360)]
        self.assertEqual(vtoc[:10], bytes([2, 0xF2, 3, 0xC3, 2, 0, 0, 0, 0, 0]))
        free = sum(bin(b).count('1') for b in vtoc[10:100])
        self.assertEqual(free, 707)
        self.assertEqual(vtoc[99], 0xFF)
        vtoc2 = m.w.disk[(1, 1024)]
        self.assertEqual(sum(bin(b).count('1') for b in vtoc2[84:122]), 303)    # 721-1023
        self.assertEqual(vtoc2[122] | vtoc2[123] << 8, 303)

    def test_initialize_cancel(self):
        m = Machine(files(), keys='1N')
        m.run('COMINI')
        self.assertNotIn(0x22, [c for c, u, s in m.w.sio_cmds])
        self.assertTrue(m.w.files[1])

    def test_new_drive(self):
        m = Machine(keys='2')
        m.run('COMNEW')
        self.assertEqual(m.sim.peek(m['DSKNUM']), 2)
        self.assertEqual(chr(m.sim.peek(m['DISK'] + 1)), '2')

    def test_new_drive_rejects_missing_drive(self):
        m = Machine(keys='5')
        m.run('COMNEW')
        self.assertEqual(m.sim.peek(m['DSKNUM']), 1)


class TestExits(unittest.TestCase):
    """Commands that leave EDOS must hand DOSINI back first."""

    def setUp(self):
        self.m = Machine()
        s = self.m.sim
        s.poke_word(s['AXDOSI'], 0x1234)               # DOS's own DOSINI
        s.poke_word(0x0C, s['AXINIT'])                # EDOS hooked in

    def dosini(self):
        return self.m.sim.word(0x0C)

    def test_quit(self):
        self.m.sim.poke_word(0x0A, 0xA100)            # DOSVEC
        self.assertEqual(self.m.run('COMQIT', stop=['GETCOM', 0xA100]), 0xA100)
        self.assertEqual(self.dosini(), 0x1234)

    def test_goto_address(self):
        self.m.w.lines = ['A123']
        self.assertEqual(self.m.run('COMGOT', stop=['GETCOM', 0xA123]), 0xA123)
        self.assertEqual(self.dosini(), 0x1234)

    def test_goto_three_digit_address(self):
        self.m.w.lines = ['600']                      # $0600, not $0060
        self.assertEqual(self.m.run('COMGOT', stop=['GETCOM', 0x0600, 0x0060]), 0x0600)

    def test_cartridge(self):
        s = self.m.sim
        s.poke(0x06, 1)                               # TRAMSZ: cartridge present
        s.poke_word(0xBFFA, 0xA200)
        self.assertEqual(self.m.run('COMCAR', stop=['GETCOM', 0xA200]), 0xA200)
        self.assertEqual(self.dosini(), 0x1234)

    def test_no_cartridge(self):
        self.m.sim.poke(0x06, 0)
        self.assertEqual(self.m.run('COMCAR'), 'GETCOM')
        self.assertEqual(self.dosini(), self.m['AXINIT'])


class TestLoadCheck(unittest.TestCase):
    """xl's AXLOAD, run by DOS as EDOS.COM loads: MEMLO at most $1E00,
    MEMTOP at least $8000, else a message and back to DOS."""

    def check(self, memlo, memtop):
        m = Machine()
        s = m.sim
        s.poke_word(0x02E7, memlo)
        s.poke_word(0x02E5, memtop)
        s.poke_word(0x0A, 0xA100)                     # DOSVEC
        return m, m.run('AXCHECK', stop=['AXCHK3', 0xA100])

    def test_fits(self):
        for memlo, memtop in ((0x1E00, 0x8000), (0x1CFC, 0x9C1F), (0x0700, 0xBC1F)):
            m, at = self.check(memlo, memtop)
            self.assertEqual(at, 'AXCHK3', (hex(memlo), hex(memtop)))
            self.assertEqual(m.screen, '')

    def test_dos_too_big(self):
        m, at = self.check(0x1E01, 0x9C1F)
        self.assertEqual(at, 0xA100)
        self.assertIn('EDOS loads at $1E00: MEMLO is above it', m.screen)

    def test_not_enough_memory(self):
        m, at = self.check(0x1CFC, 0x7FFF)
        self.assertEqual(at, 0xA100)
        self.assertIn('EDOS needs memory up to $8000', m.screen)

    def test_it_runs_before_edos_loads(self):
        # its segment and INITAD come first in EDOS.COM, above the program
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build',
                               'EDOS.COM'), 'rb') as f:
            data = f.read()
        first = data[2] | data[3] << 8
        self.assertEqual(first, Sim()['AXLOWM'])
        self.assertGreater(first, Sim()['VAREND'])
        i = 6 + (data[4] | data[5] << 8) - first + 1
        self.assertEqual(data[i:i + 4], bytes([0xE2, 0x02, 0xE3, 0x02]))   # INITAD


class TestEscCancels(unittest.TestCase):
    """ESC, and BREAK, at any question or prompt: as if the answer were no.
    Nothing is written, erased or changed, what was typed is thrown away,
    and EDOS goes back to the menu (the family's guidelines, 3.4)."""

    ESC = '\x1b'
    # (what, the command, the answers before the prompt, L(ine) or K(ey))
    PROMPTS = [
        ('menu', 'GETCOM', [], 'K'),
        ('Files on Disk: file spec', 'COMDIR', [], 'L'),
        ('Copy Files: file spec', 'COMCPY', [], 'L'),
        ('Copy Files: target drive', 'COMCPY', [('L', 'TEXT.TXT')], 'K'),
        ('Duplicate Disk: insert source', 'COMDUP', [], 'K'),
        ('Duplicate Disk: target drive', 'COMDUP', [('K', 'Y')], 'K'),
        ('Erase Files: file spec', 'COMERA', [], 'L'),
        ('Erase Files: are you sure', 'COMERA', [('L', 'TEXT.TXT')], 'K'),
        ('Initialize Disk: density', 'COMINI', [], 'K'),
        ('Initialize Disk: are you sure', 'COMINI', [('K', '1')], 'K'),
        ('Protect Files: file spec', 'COMPRC', [], 'L'),
        ('Unprotect Files: file spec', 'COMUNP', [], 'L'),
        ('Rename Files: old name', 'COMREN', [], 'L'),
        ('Rename Files: new name', 'COMREN', [('L', 'TEXT.TXT')], 'L'),
        ('Rename Files: are you sure', 'COMREN', [('L', 'TEXT.TXT'), ('L', 'NEW.TXT')], 'K'),
        ('Save Binary: file', 'COMSAV', [], 'L'),
        ('Save Binary: start', 'COMSAV', [('L', 'OUT.COM')], 'L'),
        ('Save Binary: end', 'COMSAV', [('L', 'OUT.COM'), ('L', '5000')], 'L'),
        ('Save Binary: run address', 'COMSAV', [('L', 'OUT.COM'), ('L', '5000'), ('L', '50FF')], 'L'),
        ('Load Binary: file spec', 'COMLOA', [], 'L'),
        ('Load Binary: run it', 'COMLOA', [('L', 'PROG.COM')], 'K'),
        ('Go To Address', 'COMGOT', [], 'L'),
        ('View File: file spec', 'COMVIE', [], 'L'),
        ('View File: position', 'COMVIE', [('L', 'TEXT.TXT')], 'L'),
        ('View File: more', 'COMVIE', [('L', 'BIG.DAT'), ('L', '0')], 'K'),
        ('Analyze Sector: sector', 'COMANA', [], 'L'),
        ('Analyze Sector: next', 'COMANA', [('L', '10')], 'K'),
        ('Memory Status: address', 'COMMEM', [], 'L'),
        ('Memory Status: next', 'COMMEM', [('L', '5000')], 'K'),
        ('New Drive', 'COMNEW', [], 'K'),
        ('Byte Compare: first file', 'COMCMP', [], 'L'),
        ('Byte Compare: second file', 'COMCMP', [('L', 'TEXT.TXT')], 'L'),
        ('Write EDOS: are you sure', 'COMWRT', [], 'K'),
    ]

    def cancel(self, entry, before, kind, key, typed='AB'):
        lines = [t for k, t in before if k == 'L']
        keys = ''.join(t for k, t in before if k == 'K')
        if kind == 'L':
            lines.append(typed + key)                  # part typed, then ESC
        else:
            keys += key
        m = Machine(files(), lines=lines, keys=keys)
        before_files = {d: {n: bytes(v[0]) for n, v in fs.items()} for d, fs in m.w.files.items()}
        stop = ['NLMENU'] if entry == 'GETCOM' else ['GETCOM']
        at = m.run(entry, stop=stop + [0x5000, 0xA100], max_steps=60_000_000)
        return m, at, before_files

    def nothing_done(self, m, before_files, what):
        m.close_files()
        after = {d: {n: bytes(v[0]) for n, v in fs.items()} for d, fs in m.w.files.items()}
        self.assertEqual(after, before_files, f'{what}: files changed')
        cios = [dict(t[1]) for t in m.w.trace if t[0] == 'CIO']
        for c in cios:
            self.assertNotIn(c['cmd'], (0x20, 0x21, 0x23, 0x24, 0xFE), f'{what}: {c}')
            if c['iocb'] > 0x10:
                self.assertFalse(c['cmd'] == 3 and c['ax1'] & 8, f'{what}: opened to write')
                self.assertNotEqual(c['cmd'], 0x0B, f'{what}: put')
        writes = [c for c, u, s in m.w.sio_cmds if c in (0x21, 0x22, 0x4F, 0x50, 0x57)]
        self.assertEqual(writes, [], f'{what}: SIO writes')
        self.assertEqual(m.sim.peek(m['DSKNUM']), 1, f'{what}: drive changed')
        self.assertNotIn('Stopped', m.screen)

    def test_esc_and_break_at_every_prompt(self):
        for what, entry, before, kind in self.PROMPTS:
            for name, key in (('ESC', self.ESC), ('BREAK', BRK)):
                with self.subTest(prompt=what, key=name):
                    m, at, before_files = self.cancel(entry, before, kind, key)
                    self.assertIn(at, ('GETCOM', 'NLMENU'), f'{what}: went to {at}')
                    self.nothing_done(m, before_files, what)

    def test_a_cancelled_line_is_thrown_away(self):
        # Rename: "NE" typed, then ESC: no file named NE
        m, at, before_files = self.cancel('COMREN', [('L', 'TEXT.TXT')], 'L', self.ESC, 'NE')
        self.assertEqual(at, 'GETCOM')
        self.assertIsNone(m.file(1, 'NE'))
        self.assertIsNotNone(m.file(1, 'TEXT.TXT'))

    def test_typed_line_editing(self):
        # BACK S ($7E) deletes; arrows, CLEAR and inverse keys are not taken;
        # BACK S on an empty line does nothing
        for typed, want in (('*.TXX\x7eT', 'D1:*.TXT'), ('\x7e*.COM', 'D1:*.COM'),
                            ('*.\x1c\x1d\x7dCOM', 'D1:*.COM'), ('*.CO\xc1M', 'D1:*.COM')):
            with self.subTest(typed=repr(typed)):
                m = Machine(files(), lines=[typed])
                m.run('COMDIR')
                self.assertEqual(m.opened(), [want])

    def test_initialize_takes_only_1_to_3(self):
        # any other key at the density was taken as a density, and formatted
        for key in ('0', '4', 'X', ' ', '\x9b'):
            with self.subTest(key=repr(key)):
                m = Machine(files(), keys=key + 'Y')
                before = {d: {n: bytes(v[0]) for n, v in fs.items()} for d, fs in m.w.files.items()}
                self.assertEqual(m.run('COMINI'), 'GETCOM')
                self.nothing_done(m, before, 'density ' + repr(key))

    def test_esc_stops_duplicate_disk(self):
        for name, poke in (('ESC', (0x02FC, 0x1C)), ('BREAK', (0x11, 0))):
            with self.subTest(key=name):
                m = Machine(keys='YY')
                self.assertEqual(m.run('COMDUP', stop=['DSKCPY']), 'DSKCPY')
                m.sim.poke(*poke)                         # pressed as it starts reading
                # on to the prompt: GETCOM has put the main bank back
                self.assertEqual(m.run('DSKCPY', a=0x52, stop=['GETCOM_W'],
                                       max_steps=60_000_000), 'GETCOM_W')
                self.assertIn('Stopped', m.screen)
                reads = [s for c, u, s in m.w.sio_cmds if c == 0x52]
                self.assertIn(1, reads)
                self.assertNotIn(2, reads, 'one sector, then it stops')
                self.assertEqual([c for c, u, s in m.w.sio_cmds if c == 0x57], [])
                self.assertEqual(m.sim.peek(PORTB), m.sim.peek(m['BANKS']))   # main bank back
                self.assertEqual(m.sim.peek(0x02FC), 0xFF)                    # the key is used

    def test_break_at_a_typed_line(self):
        # BREAK seen by GETKEY itself (BRKKEY 0), as the OS's K: may not look
        m = Machine(files(), lines=['TEXT.TXT'])
        m.sim.poke(0x11, 0)
        self.assertEqual(m.run('COMREN'), 'GETCOM')
        self.assertIsNotNone(m.file(1, 'TEXT.TXT'))
        self.assertNotEqual(m.sim.peek(0x11), 0)              # BREAK taken

    def test_esc_stops_copy_files(self):
        m = Machine(files(), lines=['D1:*.*'], keys='2')
        m.sim.poke(0x02FC, 0x5C)                          # SHIFT+ESC
        self.assertEqual(m.run('COMCPY', max_steps=60_000_000), 'GETCOM')
        m.close_files()
        self.assertIn('Stopped', m.screen)
        self.assertEqual(sorted(m.w.files[2]), ['OTHER.DAT'])     # nothing copied


class TestStartAndReset(unittest.TestCase):
    def test_first_start_hooks_dosini_and_reset_reenters(self):
        m = Machine()
        s = m.sim
        s.poke(0x9000, RTS)                           # DOS's reset handler
        s.poke_word(0x0C, 0x9000)
        m.run('PRE_START', watch=[0x9000])
        self.assertEqual(s.word(0x0C), m['AXINIT'])
        self.assertEqual(s.word(m['AXDOSI']), 0x9000)
        self.assertIsNone(m.hits.get(0x9000))        # DOS has set up already
        m.run('AXINIT', watch=[0x9000])               # RESET: OS calls DOSINI
        self.assertEqual(m.hits.get(0x9000), 1, "DOS reset handler not chained")
        self.assertIn('EDOS 3.8', m.screen)

    def test_rerun_keeps_original_dosini(self):
        m = Machine()
        s = m.sim
        s.poke(0x9000, RTS)
        s.poke_word(0x0C, 0x9000)
        m.run('PRE_START')
        m.run('PRE_START')                            # EDOS run again
        self.assertEqual(s.word(m['AXDOSI']), 0x9000)

    def test_escape_returns_to_menu_with_clean_stack(self):
        m = Machine(files(), lines=['TEXT.TXT'])      # no key: Esc at "Are You Sure?"
        m.run('COMERA')
        self.assertIsNotNone(m.file(1, 'TEXT.TXT'))
        m.sim.mpu.step()                              # GETCOM: LDX STKPTR
        m.sim.mpu.step()                              # TXS
        self.assertEqual(m.sim.mpu.sp, 0xFD)


class TestFont(unittest.TestCase):
    """EDOS loads D:AERA.FNT below the screen at start and selects it."""

    def setUp(self):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from font import aera_font
        self.font = aera_font()

    def start(self, files, ramtop=0xA0):
        m = Machine(files)
        s = m.sim
        s.poke(0x6A, ramtop)                          # RAMTOP
        s.poke(0x9000, RTS)
        s.poke_word(0x0C, 0x9000)
        m.run('PRE_START')
        return m

    def test_loads_and_selects_font(self):
        m = self.start({1: {'AERA.FNT': self.font}})
        self.assertIn('D:AERA.FNT', m.opened())
        self.assertEqual(m.sim.peek(0x2F4), 0x98)                 # CHBAS
        self.assertEqual(m.mem(0x9800, 1024), self.font)
        self.assertNotIn('Error', m.screen)
        self.assertEqual(m.w.open, {}, "font file left open")

    def test_no_font_file_keeps_rom_font_silently(self):
        m = self.start({1: {}})
        self.assertEqual(m.sim.peek(0x2F4), 0xE0)                 # the ROM's
        self.assertEqual(m.sim.peek(m['AXFPG']), 0xE0)
        self.assertNotIn('Error', m.screen)
        self.assertIn('EDOS 3.8', m.screen)

    def test_short_file_is_not_used(self):
        m = self.start({1: {'AERA.FNT': self.font[:500]}})
        self.assertEqual(m.sim.peek(m['AXFPG']), 0xE0)
        self.assertEqual(m.sim.peek(0x2F4), 0xE0)

    def test_no_room_below_screen(self):
        m = self.start({1: {'AERA.FNT': self.font}}, ramtop=0x80)   # 16K cartridge
        self.assertNotIn('D:AERA.FNT', m.opened())
        self.assertEqual(m.sim.peek(m['AXFPG']), 0xE0)
        self.assertEqual(m.sim.peek(0x2F4), 0xE0)

    def test_reset_reselects_without_reloading(self):
        m = self.start({1: {'AERA.FNT': self.font}})
        m.sim.poke(0x2F4, 0xE0)                                   # OS reset
        m.run('START')
        self.assertEqual(m.opened().count('D:AERA.FNT'), 1)
        self.assertEqual(m.sim.peek(0x2F4), 0x98)

    def test_exits_restore_rom_font(self):
        m = self.start({1: {'AERA.FNT': self.font}})
        m.sim.poke_word(0x0A, 0xA100)
        self.assertEqual(m.run('COMQIT', stop=['GETCOM', 0xA100]), 0xA100)
        self.assertEqual(m.sim.peek(0x2F4), 0xE0)

    def test_loader_protects_the_font_only_when_loaded(self):
        # a program over AERA.FNT's pages ($9800-$9BFF): EDOS's font goes
        # first (ROM font, RESET to DOS); with the ROM font those pages
        # are just memory, and EDOS stays
        over = binfile((0x9900, b'\xEA' * 16), run=0x9900)
        for font, gone in ((True, True), (False, False)):
            with self.subTest(font=font):
                m = self.start({1: dict({'OVER9.COM': over}, **({'AERA.FNT': self.font} if font else {}))})
                m.w.lines, m.w.keys = ['OVER9.COM'], ['N']
                m.sim.poke_word(0x0A, 0xA100)                         # DOSVEC
                at = m.run('COMLOA', stop=['GETCOM', 0xA100])
                self.assertEqual(m.mem(0x9900, 16), b'\xEA' * 16)
                self.assertEqual(at, 0xA100 if gone else 'GETCOM')
                self.assertEqual(m.sim.peek(0x2F4), 0xE0)

    def test_running_a_program_restores_rom_font(self):
        m = self.start({1: {'AERA.FNT': self.font, 'PROG.COM': PROG}})
        m.w.lines, m.w.keys = ['PROG.COM'], ['Y']
        self.assertEqual(m.run('COMLOA', stop=['GETCOM', 0x5000]), 0x5000)
        self.assertEqual(m.sim.peek(0x2F4), 0xE0)


if __name__ == '__main__':
    unittest.main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
"""The release gate's timings: the disk jobs a user waits for, run on the
emulated 6502 as difftest.py runs them.

  timings.py [BUILD]          the table for BUILD (default build/)
  timings.py OLD NEW          both, and FAIL when NEW is slower

For each job: the 6502 cycles EDOS itself spends (the simulated DOS and
drive take none, so this is EDOS's own work) and its CIO and SIO calls
(each one a DOS or drive round trip on the Atari). Fewer is faster; a
candidate must not need more of either than the last release.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import difftest  # noqa: E402

BIG = difftest.BIG
JOBS = {
    'Copy Files, 20,000 bytes, D1 to D2':
        dict(entry='COMCPY', lines=['D1:BIG.DAT'], keys='2', files={1: {'BIG.DAT': BIG}}),
    'Copy Files, all of BASE, D1 to D2': difftest.SCENARIOS['copy_to_d2'],
    'Duplicate Disk, single density': difftest.SCENARIOS['duplicate'],
    'Duplicate Disk, enhanced density': difftest.SCENARIOS['duplicate_enhanced'],
    'Duplicate Disk, double density': difftest.SCENARIOS['duplicate_double'],
    'Byte Compare, 20,000 bytes, the same':
        dict(entry='COMCMP', lines=['A.DAT', 'B.DAT'], files={1: {'A.DAT': BIG, 'B.DAT': BIG}}),
    'View File, two screens': difftest.SCENARIOS['view'],
}
for _d, _files in difftest.FULL.items():
    JOBS[f'Copy Files, a full {_d}-density disk'] = dict(
        entry='COMCPY', lines=['D1:*.*'], keys='2', files={1: _files})
    JOBS[f'Files on Disk, a full {_d}-density disk'] = dict(
        entry='COMDIR', lines=[''], files={1: _files})


def measure(build, sc):
    made = []

    class Counting(difftest.Sim):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            made.append(self)

    real, difftest.Sim = difftest.Sim, Counting
    try:
        r = difftest.run(build, sc)
    finally:
        difftest.Sim = real
    if r['note']:
        raise SystemExit(f"{build}: {r['note']}")
    calls = sum(1 for t in r['trace'] if t[0] in ('CIO', 'SIO'))
    return made[0].mpu.processorCycles, calls


def table(build):
    return {name: measure(build, sc) for name, sc in JOBS.items()}


def main(argv):
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    builds = argv or [os.path.join(root, 'build')]
    results = [table(b) for b in builds]
    worse = False
    for name in JOBS:
        row = f"{name:44}"
        for i, r in enumerate(results):
            cyc, calls = r[name]
            row += f" {cyc:>11,} cycles {calls:>5} calls"
            if i and (cyc > results[0][name][0] or calls > results[0][name][1]):
                row += "  SLOWER"
                worse = True
        print(row)
    if len(results) > 1:
        print("FAIL: slower than the last release" if worse else "PASS: nothing slower")
    return 1 if worse else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

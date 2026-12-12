# Notes for working on EDOS

- **The name** reads "AERA | Erez Yaary" wherever it is given: copyright
  lines (`Copyright (C) 2026 AERA | Erez Yaary`), the docs, and as the
  author of every commit:
  `git commit --author="AERA | Erez Yaary <yaary@me.com>"`, with Claude as
  the signing committer (AERA-Atari, `standards/GITHUB-IDENTITY.md`). On
  GitHub, text says what was decided and when ("decided 22 Nov 2026"),
  never who asked; nothing the owner gives a session is committed.
- **Only formal releases leave the build machine.** The owner gets vX.Y
  releases made by the Release workflow from `main`, nothing else: no test
  builds, no dev builds, no CI artifacts, no builds from a branch. Work
  lands on `main`. If a release doesn't work, roll back with a release:
  revert on `main`, release the next number, and say in the bad release's
  notes that it is withdrawn and which one to use.
- **The one automatic update** (decided 15 Oct 2026): on each push to
  `main`, CI replaces the latest release's `EDOS.ATR` and `EDOSTEST.ATR` when
  the built `EDOS.COM` is byte for byte the release's, so the disk carries the
  current sources. A changed program waits for the next release.
- **Talking with the owner** (decided 18 Oct 2026): no progress or
  in-between messages. Write only when he has to decide something, with a
  short context. For analysis: the information, your assessment, and what
  he should do.

  **Messages to the owner** (decided 12 Dec 2026; AERA-Atari 494325fa).
  Write to the owner only when a milestone is reached (a release out, a
  phase done, a body of work finished), an analysis has reached its
  conclusion (what was found, the assessment, what he should do), or he has
  a decision to make. No intermediate steps or progress logs ("started",
  "running", "committed to main, waits for the release", "patch sent to the
  hub", "nothing needed from you"). Work between milestones goes to the
  AERA Orchestrator, complete. This holds for the reply at the end of each
  turn too: a turn that reached none of these ends without a message to
  the owner. When a turn is woken by a background task, a rig's end, a
  monitor or another session's message and reaches none of them, it ends
  with no text at all: no "still running", "waiting for X" or "nothing
  needs your decision", never the same status line twice, and no summary
  of what was just checked (AERA-Atari a29aa2d6).

  **Who decides what** (decided 31 Oct 2026; the guidelines' "Who decides
  what"). The owner's part, put to him before the work as a decision with
  a short context:
  - new programs and ideas, their core capabilities, and how they work with
    the other programs;
  - the user experience: the look, the layout, the way through a task, the
    words, the icons, the defaults;
  - phases: work stays inside the approved phase; at its end, one phase
    report (what it set out to do, what was done with the release links,
    what is left, the next phase as a proposal), and the next phase starts
    when he says so;
  - priorities and conflicts between programs or sessions (through the AERA Orchestrator,
    with its options and recommendation).

  How it is made is the team's, without asking: code, structure, shared
  code, tests, measurements, fixes, docs and releases inside an approved
  phase.
- **Pushing** (decided 18 Oct 2026): work is committed and pushed to `main`
  without asking first.
- **Releases** (decided 23 Oct and 26 Nov 2026; guidelines 1.2). Releases
  go out without asking, and fewer of them, each carrying more:
  - Changes gather on `main` and go out together when a body of work is
    complete: the fixes known at the time and the phase's features, as one
    candidate through the gate below and the AERA Orchestrator's family check.
  - The one exception: a fault that loses or damages data, a security
    fault, or a crash or breakage that stops users working goes out on its
    own at once, with only that fix, and its notes say why.
  - A fault a user reports is fixed with a test made from scratch that
    shows it; it rides the next release unless it is one of those.
  - A feature ships whole (decided 6 Dec 2026): a body of work is never
    split across releases to get part of it out sooner; it goes out
    complete, with the fixes made meanwhile, in one release.
  - Docs and test changes need no release. The AERA Orchestrator's shared fixes ride the
    next release unless the AERA Orchestrator names one as the exception.
  - **Nothing known waits behind a release** (decided 26 Nov 2026; AERA-Atari
    bf0b8d5, c8429a7). Before a release, fold in every known fault and
    pending item that can be done within a few days. The candidate message
    to the AERA Orchestrator lists what was left out and why; the AERA Orchestrator checks it before its
    go. A reported fault that is waiting goes into the release being
    prepared, not the one after. In maintenance this decides what a release
    carries, not whether there is one.

  **The gate, against regressions** (decided 17 Nov 2026, AERA-Atari
  a22574e). Users depend on EDOS, so a code candidate is tested in every
  configuration and must not get slower:
  - `make test`;
  - atari800 on every machine and DOS EDOS supports, with `a8check.py
    start` and `a8check.py mac65` (the MAC/65 cartridge image kept where
    the session can reach it, never in git);
  - `tools/timings.py` against the last release's build, with nothing
    slower (the jobs and the 3.9 baseline: `docs/TESTS.md`).

  Send the AERA Orchestrator the candidate and the results before releasing. Then give
  the owner the link in one line, with anything he has to do, and send the
  AERA Orchestrator the link. Decisions that are his ("Who decides what", above) still
  go to him first.
- **Text-only changes** (decided 18 Oct 2026): a change to the docs alone
  (README, `docs/`, CLAUDE.md) is pushed to `main` once it reads right,
  without the full test runs, and doesn't wait behind code still under test.
  It needs no release of its own: it goes out with the next one.
- **Disk access** (decided 18 Oct 2026): Copy Files and Duplicate Disk stay
  as they are, an exception to XL guidelines 5.5. Copy reads into the
  extended banks, 16K a GET and PUT, and needs extended memory; it doesn't
  use main memory. Duplicate reads the whole disk by SIO, then writes it.

## Maintenance mode (decided 1 Nov 2026; changed 17 Nov 2026)

EDOS is in maintenance mode while EWeb, EPDF and EPlay go to 1.0 (AERA-Atari, ATARI-XL-GUIDELINES.md, section 10). Until the owner ends it:
- No new features and no speed rounds of its own.
- Every family rule still holds, and EDOS is told of each. The AERA Orchestrator notifies
  EDOS of each new or changed XL rule and each `xl/` fix; EDOS takes them
  (a sync of `xl/`, the rule's change), and they ride the next release,
  which is reviewed with the owner through the AERA Orchestrator.
- A fault of the kind above (data, security, a crash or breakage that stops
  users working) gets its own release at once. Its notes say why.
- Nothing runs in the background; the session waits for the owner or the AERA Orchestrator.
- Only the owner's explicit word ends this mode. The AERA Orchestrator passes it on.

# Starting a fresh session

Paste the prompt below into a new Claude Code session on this repository.
It is kept here so it survives the session that wrote it; update it at the
end of each session.

---

I'm continuing work on **EQ Drawer**, my JSFX for REAPER that lets you
draw an EQ: you pencil in the curve you want, and it finds the bands
(bells, shelves, cuts, up to twelve, each a REAPER slider) that make it.
Natural plays them with no delay, matched to the analog shape; Linear
keeps every frequency's timing. I'm a musician, not a programmer, so
please explain everything in musical terms (what I'll hear, which
frequencies), with numbers you've measured. I want it as transparent as
possible, and no oversampling.

Where we are: **version 1.3.1**, published in `index.xml` on `main`. Kalibre's themes and what a click changes fading came in 1.1 (22 December 2026), and its twenty themes in 1.3 (28 December). 1.3.1 (31 December) keeps every band at its frequency when the sample rate changes. It
is the sister of Audio Drawer and Filter Drawer (KallumS/Audio-Drawer,
KallumS/Filter-Drawer), in the house style of my Good Idea repo
(KallumS/Good-Idea), following Apple's HIG. 1.0.1 (a quick, rough drawing
gets its bands where they matter, 0011) and 1.0.2 (the cost of a tall,
narrow bell works at last) came from playing it in my Kalibre app, which
runs it with REAPER's own EEL2. It passes every test outside REAPER (901
checks) but has **not been loaded in REAPER itself yet** - if I report what
happens when I do, start there. The first session's chat (building 1.0)
is in `docs/EQ Drawer backup 021226.odt`. It is GPL 3.0 (AGPL 3.0 until 21 December).

Kalibre's main has 1.3.1 since 31 December 2026 (its 1.1.17, not released
yet). The latest chat, from the outside review to there, is in
`docs/EQ Drawer backup 010127.odt`.

Before you change anything, please:

1. Read `CLAUDE.md` all the way through - especially "EEL2, as REAPER
   reads it" (names ignore case!) and "What has been learned".
2. Skim `docs/decisions/README.md` (0006 and 0011 are how the fit reads
   a drawing) and the latest session logs in `docs/sessions/`.
3. Run `tools/test.sh` (Python 3 with numpy and Pillow, about four
   minutes) and confirm everything passes.

At the end of a session, back up the chat with `tools/backup.py` (a new
dated `.odt` in `docs/`) and update this prompt.

How I like the work done: every change is a release - tests for what the
change promises, each proved to bite with `tools/bite.sh`, then the
version in `EQ Drawer.jsfx`, a decision record, CLAUDE.md, the README and
the session log, a commit, a new `<version>` in `index.xml` pinned to that
commit with a changelog in my words, and a push. Don't open a pull request
unless I ask. Settle what a sensible default can settle and tell me; ask
me only what is mine to decide.

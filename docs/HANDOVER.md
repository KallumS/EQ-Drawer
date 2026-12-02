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

Where we are: **version 1.0**, published in `index.xml` (on the branch
`ccr-f4df5050-i9jux6` until I merge it). It is the sister of Audio Drawer
and Filter Drawer (KallumS/Audio-Drawer, KallumS/Filter-Drawer), in the
house style of my Good Idea repo (KallumS/Good-Idea), following Apple's
HIG. It has passed every test outside REAPER but has **not been run in
REAPER yet** - if I report what happens when I load it, start there. The
first session's chat is in `docs/EQ Drawer backup 021226.odt`.

Before you change anything, please:

1. Read `CLAUDE.md` all the way through - especially "EEL2, as REAPER
   reads it" (names ignore case!) and "What has been learned".
2. Skim `docs/decisions/README.md` (0006 is how the fit reads a drawing)
   and the latest session log in `docs/sessions/`.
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

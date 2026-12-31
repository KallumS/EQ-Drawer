# EQ Drawer

Draw an EQ, for REAPER. Pencil in the curve you want - higher is louder,
lower is quieter, down to the floor cuts away - and when you let go, EQ
Drawer finds the bands that make it: bells, shelves and cuts, as an
engineer would set them. Then move any band by hand, or automate it.

![EQ Drawer: tools on the left, the EQ over the spectrum in the middle, the library on the right](docs/images/eq-drawer-bands.png)

Draw a hump and you get one bell. Draw a smile and you get a low shelf, a
dip and a high shelf. Draw a wall down to the floor at 60 Hz and you get
one steep low cut there - nothing else. The yellow line is the EQ you
hear; the thin grey line under it is what you drew, showing only where the
bands can't follow; the status line says how close they are: "Within 0.3
dB of your drawing on average."

Frequencies run from 20 Hz on the left to 20 kHz on the right, an octave
the same width all the way across; levels from +24 dB at the top to −36 at
the bottom, the floor. Behind it all, the **spectrum**: what comes in as a
grey mountain, what goes out as a line over it.

## Transparent

- **Natural** (the default): no delay at all. Most digital EQs squash a
  band's shape near the top of the range - a 9 dB bell at 15 kHz comes out
  nearly 5 dB wrong at 48 kHz. EQ Drawer makes each band two ways and keeps
  whichever is closer to the true analog shape, so that bell is within
  0.7 dB, without oversampling. Every change glides over 10 ms, so drawing,
  dragging and automation never click.
- **Linear**: every frequency keeps its timing - the bands' exact analog
  shape as one long filter, 0.7 seconds long so even a narrow notch at
  40 Hz keeps its depth. It delays the sound by about 0.4 seconds at 44.1
  or 48 kHz (0.2 at 96, where the filter lasts half as long), which REAPER
  makes up for on playback.
- With no bands and Output at 0 dB, what comes out in Natural is exactly
  what went in, bit for bit; in Linear, the same but for its delay and
  rounding far too small to hear. A band at 0 dB isn't played at all. Bypass, once it has glided, is the
  plain sound exactly.

## The bands

Up to twelve, each a **Bell**, **Low Shelf**, **High Shelf**, **Low Cut**
or **High Cut** (12, 24 or 48 dB an octave), and each four REAPER sliders -
type, frequency, gain, width - so each can be automated. **Bands** (8 to
start) sets how many the fit may use: fewer is broader and gentler, more
follows every detail. Where a quick stroke leaves something no EQ band can make (a
jagged edge), the fit doesn't spend its bands there: it moves on to what
the bands can follow.

With the **Bands** tool (A): drag a band's dot to move it in pitch and
level; scroll over it to make it wider or narrower; double-click a dot to
remove its band, or the canvas to add one. The chosen band's settings show
on the left. Moving a band makes your drawing the EQ's shape, so the two
always agree.

![A band chosen: its dot ringed, its own shape in grey, its settings on the left](docs/images/eq-drawer.png)

## The tools

Photoshop's tools, with Photoshop's keys:

| | Key | What it does |
| --- | --- | --- |
| **Bands** | A | Moves, widens, adds and removes bands (Photoshop's Direct Selection). |
| **Move** | V | Drags the selection to other frequencies and up or down. With nothing selected, moves the whole drawing. |
| **Select** | M | Drag across to choose a range of frequencies. Drag its right edge to **spread it wider or squeeze it**; its top edge to make it **deeper or shallower**. |
| **Pencil** | N | Draws exactly where you drag. |
| **Brush** | B | Paints toward the pointer with a soft edge. |
| **Line** | U | A straight line: a steady slope. |
| **Eraser** | E | Paints back toward 0 dB. |
| **Smooth** | R | Rounds off the drawing under the brush. |
| **Smudge** | Shift+R | Pushes the drawing along with the pointer. |
| **Boost** | O | Raises the drawing under the brush. |
| **Cut** | Shift+O | Lowers it. |

`[` and `]` change the brush's size, the number keys its strength.
**Space** switches between the EQ and the plain sound.

## The menus

- **File** - Reset to Flat, Keep EQ in Library.
- **Edit** - Undo and Redo (every stroke and band move is one step,
  named), Copy, Paste, Flatten (Delete), Select All, Deselect.
- **Transform** - Upside Down, Reverse, Up an Octave, Down an Octave,
  Deeper, Shallower, Up 3 dB, Down 3 dB, Center on 0 dB.
- **Shape** - Smooth, Only Cuts, Only Boosts.
- **Bands** - Fit Again (Cmd+F, Ctrl+F on Windows), Fewer Bands, More
  Bands, Remove Band, Remove All Bands.
- **View** - Show Spectrum, and Text Size, 100% to 200%.
- **View → Theme**: the window in any of Kalibre's twenty colour themes:
  Midnight Yellow (as it always was), Violet Lime, Crimson Night, Obsidian,
  Silver Lagoon, Cobalt Flare, Emerald Glow, Ember Gold, Frostbite, Copper
  Tide, Plum Gold, Pebble Lemon, Graphite Tangerine, Gunmetal Blue, Slate
  Mint, Ink Azure, Chalk Apricot, Concrete Green, Steel Turquoise and Linen
  Meadow. Silver Lagoon, Pebble Lemon, Chalk Apricot, Concrete Green and Linen
  Meadow are the light ones.
- What a click changes in the window passes from how it was to how it is,
  instead of jumping. **Fades** in the same menu turns them off.

Edits work on the selection, or on the whole drawing when nothing is
selected.

## The sound

| | |
| --- | --- |
| **Amount** | How much of the boosts and cuts: 100% as drawn, 50% half, 200% twice. The low and high cuts stay. |
| **Output** | The level of what comes out. |
| **Natural / Linear** | No delay, or every frequency's timing kept (about 0.4 s of delay at 44.1 or 48 kHz, made up for by REAPER). |
| **Bypass** | The plain sound, to compare (Space). |

All are REAPER sliders too, as is every band, so they can be automated.

## The library

Starting points, each set as an engineer would set it: Flat, Low Cut,
High Cut, Subsonic, Warmth, De-Mud, Presence, Air, Smile, Telephone,
Vocal, Kick, Snare, Bass, Acoustic, Cymbals, Loudness and Tilt. **Mine**
keeps up to eight of your own - the drawing and its bands - with **Keep
Current EQ**; they are saved with the project and in any preset.

![A drawing with a wall at each end and a hump: two cuts and a bell](docs/images/eq-drawer-draw.png)

## Installing

Needs REAPER 7.

With ReaPack: **Extensions > ReaPack > Import repositories…**, paste

    https://raw.githubusercontent.com/KallumS/EQ-Drawer/main/index.xml

then **Extensions > ReaPack > Browse packages**, find **EQ Drawer** and
install it.

By hand: copy the five files in `effects/` into one folder in REAPER's
`Effects` folder (Options > Show REAPER resource path), then add **JS: EQ
Drawer** to a track's FX.

## How it is made

A JSFX (REAPER's own effect language, EEL2), in five files: the drawing
(`ed_curve.jsfx-inc`), the bands and the fit (`ed_bands.jsfx-inc`), the
sound (`ed_dsp.jsfx-inc`), the window (`ed_ui.jsfx-inc`) and the effect
that joins them. The family of Audio Drawer and Filter Drawer, in the
house style of Good Idea, following Apple's Human Interface Guidelines.
`CLAUDE.md` explains the code; `docs/decisions/` why it is the way it is.

The tests run the real effect outside REAPER, in the family's EEL2
interpreter: `tools/test.sh` (Python 3 with numpy and Pillow), about 770
checks.

## Status

Version 1.3.1. It has passed every check outside REAPER, and has run in
Kalibre (which plays it with REAPER's own EEL2), where a song made with
all the Drawers found the fault 1.0.1 fixed. It has not yet been loaded
in REAPER itself: if anything doesn't load or behave as described there,
that is the first thing to fix. Kalibre's themes and what a click changes fading came in 1.1 (22 December 2026), and its twenty themes in 1.3 (28 December).
1.3.1 (31 December) keeps every band at its frequency when the sample rate changes.

## Licence

GPL 3.0 (GNU General Public License, version 3), as Good Idea and Kalibre: see `LICENSE`.

# EQ Drawer

A JSFX for REAPER that equalises by drawing: the user draws the curve they
want - how loud each frequency comes out, 20 Hz to 20 kHz, +24 to −36 dB,
the floor meaning "cut away" - with a pencil and Photoshop's other tools,
and EQ Drawer fits up to twelve EQ bands to it (bells, shelves, cuts of
12/24/48 dB), each one four REAPER sliders, draggable as dots on the
canvas. Natural plays them with no delay, matched to the analog shape;
Linear as one linear-phase FIR. **The user is a musician, not a
programmer - explain in those terms.** They asked for it "as transparent
sounding as possible, with an additional linear phase mode", and no
oversampling.

The third of the family: Audio Drawer (KallumS/Audio-Drawer) draws a
wave, Filter Drawer (KallumS/Filter-Drawer) draws a curve heard as an FIR.
EQ Drawer is built from Filter Drawer, in the house style of Good Idea
(KallumS/Good-Idea): the colours, Apple's HIG as they read it, decision
records, session logs, tests that are proved to bite, a ReaPack index
pinned to commits. When in doubt, do what Filter Drawer does; for the
house style, what Good Idea does.

## Shape of it

| | |
| --- | --- |
| `effects/EQ Drawer.jsfx` | The effect: sliders (4 + 48 for the bands), `@init`, `@slider`, `@block`, `@sample`, `@gfx`, `@serialize`. Joins the four below. |
| `effects/ed_curve.jsfx-inc` | **The memory map**, points and frequencies, the drawing's edits (`op_*`) and brushes (`brush_*`). **No `gfx_`, no `spl`.** |
| `effects/ed_bands.jsfx-inc` | The bands: their sliders (`b_type` … `band_write`), analog shapes (`sec_ana2`, `band_ana_db`), Natural's digital designs (`sec_design`), what is heard on the canvas (`resp_update`), **the fit** (`fit_run`), history, library, thumbnails. **No `gfx_`, no `spl`.** |
| `effects/ed_dsp.jsfx-inc` | The sound: Natural's SVF sections with glides (`dsp_bands`, `iir_sample`), Linear's FIR and partitioned convolution (`design_run`, `dsp_frame`), the spectrum (`ana_update`). **No `gfx_`.** |
| `effects/ed_ui.jsfx-inc` | The window: colours, `px()`, widgets (`button`, `ui_slider`, `card`), menus, keys, the canvas, its tools and the band dots, the band panel, the library, the message, the tooltip. |
| `tests/eel.py` | Audio Drawer's EEL2 interpreter (the strict 1.0.1 one), plus `slider(i)`, slider shapes and a record of `slider_automate` (0002). |
| `tests/gfx_mock.py` | `@gfx` drawn into a Pillow image; mouse, keys and menus driven by the tests. Audio Drawer's, unchanged. |
| `tests/check.py` | `ok`, `eq`, `near`, `done`; `load`, `curve`, `set_curve`, `bands`, `set_band`, `call` (any script function by name). |
| `tools/test.sh` | The case check, then every suite (about four minutes). |
| `tools/case_check.py` | Finds a local whose name hides a global in all but case, and two globals spelt alike but for case (EEL2 ignores case). |
| `tools/check_install.py` | After a release: fetches the README's ReaPack address and compares every file with the commit's. Needs the network, so not in `test.sh`. |
| `tools/bite.sh` | Breaks the code on purpose in a copy and runs a suite: proves a test bites. |
| `tools/shot.py` | Screenshots (the README's, at 200%). |
| `tools/backup.py` | The chat, from the session's transcript, as an `.odt` in `docs/`. |
| `docs/EQ Drawer backup 021226.odt` | The first session's chat (2-8 December 2026: 1.0, and these docs brought up to 1.0.2). |
| `docs/EQ Drawer backup 010127.odt` | The chat of 30 December 2026 to 1 January 2027: the outside review, its fixes, 1.3.1 and its copy in Kalibre. |
| `docs/decisions/` | Why things are the way they are. |
| `docs/sessions/` | What happened in a session. |
| `docs/HANDOVER.md` | The prompt to start a fresh session with. |

An import carries only `@init` (functions and constants): REAPER runs the
imports' `@init` before the main file's. Imports come in this order:
curve, bands, dsp, ui - each may call only what comes before it.

## EEL2, as REAPER reads it

Audio Drawer's and Filter Drawer's lists hold. Read them before writing
EEL2; the ones that bit here are first.

- **Names ignore case.** A local `br` *is* the global `BR` inside its
  function: the first fit was nonsense because `fit_err_with` named a
  local `br` and read the band table through it. `tools/case_check.py`
  (run by `tools/test.sh`) lists any local that hides a name used in its
  function, and since 1.0.2 two globals spelt alike but for case: the
  bell cost `FIT_PEN` and the running total `fit_pen` were one name, so
  the cost was always 0 from 1.0 to 1.0.1 (now `BELL_COST`). `FLOOR` was
  renamed `DBFLOOR` (it reads as `floor()`).
- **No exponents in numbers** (`1e-6` is a syntax error): write `10 ^ -6`.
  The interpreter refuses them; `check.call` passes numbers through
  variables for that reason.
- **No chained assignment**: `a = b = 0` does not parse as hoped; write
  two.
- **Precedence**, highest first: unary `- + !`, `^`, `% << >>`, `/`, `*`,
  `-`, `+`, `& | ~`, comparisons, `&& ||`, `?:`. So `a * b / 2` is
  `a * (b / 2)`. Parenthesise.
- A nested `?:` inside an assignment inside a `?:` chain: parenthesise the
  assignment, `c ? ( x = 1; ) : ...`.
- **A function must be defined before anything calls it**, with the right
  number of arguments; no recursion (`bq_match_core` is why a cut is
  designed by a second function, not by calling itself).
- **Never define a JSFX built-in**: `slider()` is REAPER's, so the
  window's is `ui_slider`.
- **`slider(n)`** reads slider n, and `slider(n) = v` sets it. Tell REAPER
  with `slider_automate(2 ^ (n - 1))` (all 52 sliders are under 64) -
  `sl_put` does both, only when the value changed.
- Slider shapes go after the step: `0.1:log=1000` (REAPER 6.74+).
- Strings: literals, `#named`, numbered 0..1023: library names 300+, hints
  340+, history names 400..463, tool names 500+, tool hints 520+.
- `gfx_getchar`: Ctrl/Cmd+A..Z are 1..26; Tab is 9 (as is Ctrl+I), so
  check `mouse_cap & 4` first. `mouse_cap`: 1 left, 2 right, 4 Cmd/Ctrl,
  8 Shift, 16 Alt.
- `gfx_showmenu` numbers items from 1, skipping separators and submenu
  titles: `m_item` keeps `MENUACT` in step.
- `@serialize` reads and writes the same lines; values through 32-bit
  floats. A damaged project can hold NaN, which `clamp` passes on: use
  `sane(x, lo, hi, default)`.
- `ext_noinit = 1`. `@init` runs again when the sample rate changes: the
  drawing and bands are kept, the filters made again.
- `fft`: Filter Drawer's notes hold (REAPER's order; permute only to read
  by frequency; `ifft` unscaled; buffers inside one 65536 block).

## The memory map (`curve_setup`)

| | | |
| --- | --- | --- |
| `CURVE`, `CLIP`, `SCR` | 0, 1024, 2048 | the drawing (`NPTS` = 1024 points, dB); the clipboard; a drag's start |
| `RESP`, `SPEC` | 3072, 4096 | what is heard, and what comes in, dB per point |
| `THUMBS`, `USERUSED` | 5120, 7168 | thumbnails (64 an entry, 18 + 8 entries), the user's 8 flags |
| `USER` | 8192 | the user's 8, `USTRIDE` 1088 each: the drawing, then 48 band values |
| `GRID` | 17408 | the fit: `GF GP1 GT GW GR GTMP GZERO` (256 each), `BR` (12 × 256), `FT FF FG FQ FP`, steps `SF SG SQ`, scratch sections `DSC`, set-asides `GTMP2 FSAVE GSAVE BSAVE` (to 26624) |
| `SECT` | 26624 | 48 sections, `SECW` 40 each; then `BLAST`, `ACTL`, `CHK`, `GNEED` |
| `INL` … `OUTR` | 32768 | Linear's input pieces and output, 2048 apart |
| `HIST` | 65536 | the history ring, 64 steps, `HSTRIDE` 1088 each (drawing and bands) |
| `RING`, `WORK`, `ANA` | 196608, 262144, 327680 | the spectrum's ring; Linear's block and its two sums (`ACC`, `ACC2`); the spectrum's fft |
| `UIMEM` | 786432 | the window's: `CTL`, `CTLP`, `MENUACT`, `BLINE` |
| `FDL`, `HSET` | 1048576, 1179648 | Linear's last 16 blocks' spectra; its two sets of pieces, `HSTEP` (131072) apart |
| `DES`, `FIR` | 1441792, 1507328 | designing (one 65536 block, for the fft); the filter |

`options:maxmem=2097152`.

## The bands

- Band b (0-11) is sliders `BSL + 4b` … `+ 3` (`BSL` = 11): type (0 Off,
  1 Bell, 2 Low Shelf, 3 High Shelf, 4-6 Low Cut 12/24/48, 7-9 High Cut
  12/24/48), frequency, gain, Q. **The sliders are the truth**: read with
  `b_type` etc., written with `band_write` (clamped, rounded, REAPER told).
- A band is `sec_count(t)` sections (a 24 dB cut two, a 48 dB cut four,
  Butterworth Qs from `sec_q`), each a bell, shelf, high or low pass
  (`sec_kind`).
- **Analog shape**: `sec_ana2` (power gain), `band_ana_db`. Linear plays
  it; the library and `curve_from_resp` draw it.
- **Natural** (`sec_design`, 0004): the matched design (`bq_match_core`,
  Vicanek) and the bilinear one (`bq_bilinear`), the closer to the analog
  shape at the `CHK` frequencies kept; a cut is the boost inverted. A
  section is stored as its biquad and as Vicanek's powers, so
  `bq_mag2(d, sin²(w/2))` gives its gain anywhere cheaply.
- **Amount** scales bells' and shelves' gain, not cuts. A bell or shelf at
  0 dB (after Amount) is not played.
- **`bands_touch()`** after any change: `coef_req` (Natural's sections),
  `resp_req` (the canvas), `design_req` (Linear's FIR). `@slider` calls it.

## The fit (`fit_run(scratch, passes)`, 0006)

On `GN` = 256 points: the drawing `GT`, weights `GW` (0 above the Nyquist
frequency; less deep down; little within a third of an octave of a wall),
the total `GR` and each band's line `BR`. `fit_e` is the weighted sum of
squares plus each band's cost (`FP`, `fit_cost`, `BELL_COST`: a 21 dB bell
of Q 8 costs as much as half a dB from the whole drawing; shelves and cuts
nothing).
On the floor, a point is right when at or below `GNEED` (what a 48 dB cut
gives that far from the wall, down to `FLOOR_OK` −18).

`fit_add` adds the band the largest weighted difference asks for (a cut
first where the floor reaches an end: `fit_cut`); `fit_refine` nudges every
band's frequency, gain and width (pattern search, steps grow on success,
halve on failure); `fit_prune` lets go of a band not worth `FIT_KEEP`
(0.2 dB). Adding stops at `FIT_TOL` (0.5 dB) or `fit_max` bands. A band
just added that brings the total less than `FIT_KEEP_ADD` (0.05 dB) closer
is taken back at once and its stretch set aside (`GSKIP`), so the next
one goes elsewhere: a jagged stretch no band can follow no longer takes
every band (0011, Kalibre's UAT). Bells
stay within `fit_up`/`fit_down` (how far the drawing goes, +3 dB) and
under `FIT_QMAX` (8). Natural fits the digital filters (`fit_lin` 0),
Linear the analog shape.

**When it runs**: a stroke's end (`done`, from the bands there are, 12
passes); every `LIVE_EVERY` frames during a stroke (2 passes); from none on
Fit Again, Fewer/More Bands, the Bands slider, and Natural ↔ Linear (from
the bands there are). Moving a band by hand never fits: the drawing
becomes the bands' shape (`done_bands` → `curve_from_resp`).

## The sound

- **Natural** (`dsp_bands` in `@block` when `coef_req`): each changed
  band's sections designed, turned into SVF settings (`sec_target_from`)
  and glided to over `RAMP` (10 ms) a sample at a time (`iir_sample`); a
  section starting starts from nothing, one stopping glides to nothing and
  is let go (`dsp_tidy`). Output and Bypass glide too. No sections, Output
  0 dB, not bypassed: the samples are not touched.
- **Linear**: Filter Drawer's engine with the analog total (`want_db`),
  Output inside the FIR, Bypass a click; `FIRLEN` 32768 at 44.1 kHz and
  up, 16384 below (designed with an fft of `ND` = `FIRLEN`, REAPER's
  largest), a Tukey taper on the outer tenth each end (0005: Blackman
  smeared low bands); delay `PART + FIRLEN/2` (384 ms at 48 kHz) given to
  `pdc_delay`; designs at most every other piece, crossfaded over one.
- Switching mode clears the other engine's state.

## The window

Filter Drawer's rules (0010): every size through `px()`; every control
through `button`, `ui_slider` (its value text written by the caller) or
`card`, listed in `CTL`, drawn only where it `fits()`; every colour a `C_`
name from `docs/COLOUR.md`; text 7:1; no text on the canvas; messages
through `say`; Apple's words; every action through `do_action(A_...)`.

- The tools panel lists Bands first. With Bands the tool, `band_panel`
  shows the chosen band (`sel_band`): type buttons 230-234, slopes
  235-237, sliders 238-240, Remove Band 241. A slider change marks
  `band_dirty`; the step is pushed when the mouse is let go.
- Dots: `dot_x`, `dot_y` (a bell at its gain, a shelf at half, a cut at
  −3 dB), `dot_under`. Double-click: within 12 frames, 4 px, the same tool.
- The menu bar's six titles tighten their spacing to fit (`menu_bar`).
- The status line: the band under the pointer; else the frequency, note,
  pointer level and EQ there; else how many bands, the phase and its
  delay, and how close (`fit_rms`, from `fit_measure` whenever `resp_req`).

## Tests

```
tools/test.sh
EQ_DRAWER_SAY=1 python3 tests/test_bands.py    # passing checks too
```

| | |
| --- | --- |
| `test_curve.py` | Points and frequencies; every edit and brush by what it promises. |
| `test_bands.py` | The analog shapes (bells, shelves, cut slopes); Natural's designs against them (bells within 0.7 dB to 20 kHz, shelves 0.1, never worse than bilinear, cuts the boost inverted); the canvas is what plays; the fit on fifteen drawings (a hump, a tilt, a smile, walls, Telephone with and without a hump, a slope, a wave, a vowel, a notch, a small change, a hump rubbed out, Air in both modes, 24 kHz); sliders and REAPER being told; history; the library; thumbnails. |
| `test_dsp.py` | Natural: no delay, exact when flat, heard = canvas, analog shape to 20 kHz, cuts, glides (on, off, type change, automation sweep), Amount, Output, Bypass. Linear: the delay, exact when flat, the analog shape, symmetric, Output, a steep cut's depth, a notch at 40 Hz and a cut at 25 Hz, a band ringing longer than the filter leaving the rest clean, a 15 kHz bell at 48 kHz, the crossfade (no change of slope), throttled designs. Switching; the sample rate; what a project keeps; nonsense; the spectrum. |
| `test_runner.py` | `tools/test.sh` itself, with stand-in suites: one that fails, crashes or is missing makes it fail; `near()` refuses a NaN. |
| `test_ui.py` | Apple's HIG on every state (the band panel too) at 100-200% and three sizes; the canvas's words and lines; every tool, a stroke becoming bands, undo of both, the floor making a cut; the Bands tool (status, choose, drag, wheel, panel, slopes, Frequency slider, Remove, double-clicks, Delete, twelve in use, Esc); keys; Tab; text size; REAPER's sliders; Linear refitting; the Bands slider; every menu; the library and Mine; the words. |

**Prove a test bites** (`tools/bite.sh "what" test_x.py "r(path, old,
new)"`). See the session log for the 1.0 batch: what was missed at first
and how each gap was closed.

## Releasing

As Filter Drawer: `index.xml` pins every file to a commit. A release is:
tests pass, sabotages bite, bump `version:` in `EQ Drawer.jsfx`, a
decision record where a choice was made, this file, the README, the day's
session log; commit the code; add a `<version>` pinned to that commit with
a changelog in the musician's words; commit; push. Never edit a published
`<version>`. Do not rename `EQ Drawer.jsfx`.

## What has been learned

Audio Drawer's and Filter Drawer's lessons hold. New here:

- **Case.** See above: one hidden global made every fit wrong while each
  band's response was right. The case check came out of it. It checked
  only locals, and two globals spelt alike hid in plain sight until
  Kalibre's engine updater, which flags two spellings, pointed at them:
  the bell cost had never worked. Check what a constant does, not only
  that it is there.
- **A fit close to the line is not a good EQ.** The first fit matched
  drawings to a tenth of a dB with piles of tall, narrow bells. Read the
  bands it chooses, not only its error: enough and no more (0006).
- **Look where the case lives**, again: the first sabotages of the knee
  weight and of pruning were missed because no drawing needed them;
  drawings that do (a wall beside a hump, a hump rubbed out) now test
  them, and found two real faults (a +24 dB bell at a wall, a corner cut
  into a hump).
- **A click can hide at a zero crossing**: the crossfade test first
  measured the largest sample step, which a switch at a zero crossing
  doesn't make. It measures the change of slope now.
- **Dead code shows as a sabotage that changes nothing**: Linear's
  special case for flat (the general design is already an exact click)
  and a design on switching mode (the buffers start silent either way)
  were removed.
- **Inherited is not proved**: Filter Drawer's Linear (8192 samples, a
  Blackman window) passed every test here until a missed sabotage led to
  measuring a low notch: −7 dB of −20. Measure the borrowed parts against
  what this product promises.
- **The largest difference is not the best place for a band.** A quick
  stroke's jagged V took every band in 1.0 while broad, easy differences
  had none. Read where the bands go on drawings people really make: the
  UAT's is kept in `tests/data/`.
- **Bilinear vs matched**: neither alone is good to 20 kHz without
  oversampling - matched fails for resonant shelves, bilinear squashes
  near Nyquist. Keeping the closer of the two, and fitting drawings as
  heard, is what made "transparent" true. A least-squares third design
  was tried and dropped: hardly better, often unstable.

**Not yet run in REAPER itself.** 1.0.2 passes every test here (769
checks), and it has run in Kalibre, which compiles it with REAPER's own
EEL2 (ysfx): that is where 1.0.1's and 1.0.2's faults were found. No one
has loaded it in REAPER yet; when the user does, what they report comes
first. LICENSE is GPL 3.0 since 21 December (AGPL 3.0 from 1.0.1's time, `0f54798`).

**Left open** (none asked for yet): oversampling (ruled out); Linear's 0.4 s delay (a shorter Linear, as a choice); the narrowest bands at 20 Hz in Linear; a high shelf
above about 10 kHz in Natural can be a few dB off its analog shape at
extreme settings (shown truthfully; Linear exact); mid/side or left/right
apart; a dynamic EQ; a fit that tries a shelf against a bell a second
time; the fit's time in REAPER; denormals in long silences.

## Themes and fades

The window is drawn in one of twenty themes, chosen in View → Theme (0012),
and what a click changes fades. The `kt_…` functions hold both. Colours stay
written in the house scheme and are turned as they're set, so **every new
`gfx_set` or `gfx_r = …` goes through the function that ends with
`kt_turn()`**. `kt_begin()` starts a frame and `kt_end()` ends it; images 126
and 127 are theirs. New sliders go after Theme and Fades. `kt_host` set by the
host (Kalibre) means it does both itself. The code is the same in the whole
family: change it everywhere or nowhere.

## The sample rate

`srate` is watched in `@block` as well as in `@init`: with `ext_noinit`,
REAPER's documentation says not to rely on `@init` running when it changes.
`dsp_block` runs `dsp_setup` again when `srate` isn't `dsp_rate`.

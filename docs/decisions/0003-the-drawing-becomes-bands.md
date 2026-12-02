# 0003. The drawing becomes bands: fitted, not convolved

Taken 2026-12-02. Stands.

## Context

Two ways to hear a drawn curve (Filter Drawer's
[0003](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0003-the-drawing-is-the-filter.md)):

- **An FIR made from it**: exact to the drawing, but a delay, more CPU,
  nothing to automate but the whole curve, and nothing to grab after.
  Filter Drawer does this.
- **EQ bands fitted to it**: the bells, shelves and cuts every EQ has. No
  delay, little CPU, each band a slider to automate, each a dot to move -
  but only as close as a dozen bands can come.

## Decision

Bands. Up to twelve, each a bell, low or high shelf, or low or high cut
of 12, 24 or 48 dB an octave. When a stroke ends (and every sixth frame
while it is drawn, a quick fit, so it is heard as it is drawn), the fit
(`fit_run`, [0006](0006-how-the-fit-reads-a-drawing.md)) finds the bands
that come closest, starting from the bands there are. The drawing stays
as drawn, a thin grey line; the EQ it became is the yellow line over it;
the status line says how close: "Within 0.3 dB of your drawing on
average."

Moving a band by hand (its dot, the band panel, the wheel) makes the
drawing the EQ's own shape (`curve_from_resp`), so the two always agree
and the next stroke starts from what is heard.

## Consequences

- Detail finer than a dozen bands can follow is smoothed: a vowel's three
  peaks within 0.3 dB, a wave across the whole range within 0.35 dB, a
  drawn wall becomes the steepest cut there is.
- The fit runs in the window's thread when a stroke ends: 0.5-4 s in the
  interpreter, so a few to a few tens of milliseconds in REAPER (not
  measured there).
- Bands can be automated; the drawing cannot (it is not a slider).

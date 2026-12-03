# 0001. A JSFX, built like Filter Drawer

Taken 2026-12-02. Stands.

## Context

"I'd like to build an equaliser based around this idea - the user will be
able to draw in an EQ curve with their mouse. Please check the similar
repos Filter Drawer and Audio Drawer." Audio Drawer
([its 0001](https://github.com/KallumS/Audio-Drawer/blob/main/docs/decisions/0001-a-jsfx-not-a-reascript.md))
and Filter Drawer
([its 0001](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0001-a-jsfx-like-audio-drawer.md))
are JSFX, because their sound has to play live.

Filter Drawer already lets you draw a curve and hears it - as one long
filter (an FIR) made from the drawing. Its
[0003](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0003-the-drawing-is-the-filter.md)
weighed the other way - fitting EQ bands to the drawing - and set it
aside. Making EQ Drawer a second Filter Drawer would add nothing.

## Decision

A JSFX, shaped as Filter Drawer is - four files: the drawing
(`ed_curve`), the bands (`ed_bands`), the sound (`ed_dsp`), the window
(`ed_ui`) - with its widgets, menus, keys, layout, docs and tests carried
over, so the three feel like one family.

What makes it an EQ: **the drawing becomes bands** - bells, shelves and
cuts, as on any EQ - not an FIR ([0003](0003-the-drawing-becomes-bands.md)).
So it plays with no delay, costs little, can be automated band by band,
and the bands can be moved by hand after.

The user then asked for it to be "as transparent sounding as possible,
with an additional linear phase mode" (and, a moment later, no
oversampling): Natural ([0004](0004-natural-matched-bands-no-delay.md))
and Linear ([0005](0005-linear-the-analog-shape-exactly.md)).

## Consequences

- The window is drawn with `gfx_`, as the others'.
- Every band is four REAPER sliders ([0007](0007-the-bands-are-reapers-sliders.md)).
- Linear reuses Filter Drawer's partitioned convolution, so its delay is
  told to REAPER (`pdc_delay`); Natural has none.

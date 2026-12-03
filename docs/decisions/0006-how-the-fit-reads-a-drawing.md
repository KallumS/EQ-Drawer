# 0006. How the fit reads a drawing: the floor, walls, enough and no more

Taken 2026-12-02. Stands.

## Context

The first fit matched every drawing closely - and badly: a hump became six
bells, a wall became a pile of tall, narrow bells fighting each other,
Telephone a +21 dB spike at its corner. Close to the line, but not what an
engineer would set, and not transparent.

## Decision

`fit_run`, on 256 points across the canvas:

- **Add** a band where the drawing is furthest from the bands' total: a
  low or high cut where the drawing lies on the floor at an end (its
  corner where the drawing comes back to −3 dB, its slope 12, 24 or 48 dB
  from how steeply it rises); a shelf where the difference runs to an
  end; else a bell, as wide as the difference. Then nudge every band's
  frequency, gain and width while that brings the total closer (a pattern
  search).
- **Enough**: no more bands once the total is within half a dB of the
  drawing on average (`FIT_TOL`), and never more than Bands (8 unless
  set, 1-12).
- **No more**: a band that brings the total less than 0.2 dB closer, the
  others moved to make up, is let go (`FIT_KEEP`), the least useful first.
- **The floor means cut away.** Drawn on the floor, anything 18 dB down
  is right (`FLOOR_OK`) - and right beside a wall, what the steepest cut
  gives there (`GNEED`). A third of an octave either side of a wall, the
  knee counts for little: no filter makes a vertical wall, and the cut is
  the honest translation.
- **Deep counts less**: a difference where the drawing is 30 dB down
  matters less than one at 0 dB (weight 6/depth, at least a fifth).
- **Bells stay sensible**: no narrower than Q 8, no taller than the
  drawing reaches, and a tall narrow bell costs something (`fit_cost`),
  so it must do a lot of good. (From 1.0 to 1.0.1 it cost nothing: the
  constant `FIT_PEN` and the running total `fit_pen` are one name in
  EEL2, and the total was set to 0 at every fit. 1.0.2 names the constant
  `BELL_COST`, and a test measures the cost.)
- **Fitted as heard**: in Natural, against what the digital filters
  really do ([0004](0004-natural-matched-bands-no-delay.md)); in Linear,
  the analog shape. Nothing above the Nyquist frequency counts.
- **From the bands there are**: a small change to the drawing nudges the
  same bands. From none (and sorted by frequency) on Fit Again, Fewer or
  More Bands, or the Bands slider.

Measured: a hump → one bell; a smile → low shelf, dip, high shelf; a
wall at 60 Hz → one 48 dB low cut; Telephone drawn → a low cut and a high
cut and nothing else; a 24 dB slope → a 24 dB cut; a tilt → two shelves.

## Consequences

- The thresholds were set by reading the fit's choices on ten drawings,
  as Good Idea's weights were set by reading its demo.
- Left open: choosing between a bell and a shelf a second time once
  refined; the fit's speed in REAPER.

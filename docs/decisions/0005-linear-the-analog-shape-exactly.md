# 0005. Linear: the bands' analog shape, exactly, as one long filter

Taken 2026-12-02. Stands.

## Decision

**Linear** (the Phase slider; Natural and Linear over the canvas) makes
the bands' analog shape - every band's, with Amount and Output - into one
linear-phase FIR, with Filter Drawer's machinery
([its 0004](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0004-natural-by-default-linear-to-choose.md)):
the gain at every frequency, back to time, centred and shaped by a
Blackman window; 8192 samples at 44.1/48 kHz (4096 at 22-24 kHz, 16384
above 50 kHz); run in 16 pieces of partitioned convolution; a new filter
crossfaded in over one piece. The delay - one piece plus half the filter,
**96 ms** at 44.1/48 kHz - is given to REAPER, which makes up for it.

No band (or Bypass): the filter is exactly a click, so the sound comes
through exactly, only later.

Measured: the analog shape within 0.1 dB from 100 Hz to 11 kHz at
24 kHz; the 9 dB bell at 15 kHz exactly 9 dB at 48 kHz, and its analog
shape at 20 kHz; the filter symmetric about its middle, so every
frequency keeps its timing.

## Consequences

- The cost, as any linear-phase EQ's: the delay, and a little pre-echo
  before sharp sounds under steep cuts.
- The fit fits the analog shape in Linear, and what plays in Natural:
  switching mode fits again, as one step ("Linear", "Natural").

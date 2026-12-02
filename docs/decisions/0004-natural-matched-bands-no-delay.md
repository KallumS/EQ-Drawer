# 0004. Natural: matched filters, the better of two designs, no delay, gliding

Taken 2026-12-02. Stands.

## Context

"The EQ needs to be as transparent sounding as possible, with an
additional linear phase mode", and then: "Forget about the oversampling."

Most digital EQs make each band with the bilinear transform (the "audio
EQ cookbook"). It is exact at the band's frequency but squashes the shape
toward the Nyquist frequency: measured here, a 9 dB bell at 15 kHz is 4.8
dB off its analog shape at 48 kHz, a 12 dB bell at 16 kHz up to 8 dB at
44.1 kHz. Oversampling is the usual cure, and was ruled out.

## Decision

Each band's sections (a cut of 24 dB is two, of 48 dB four, Butterworth)
are designed for **Natural** (the default) in two ways, and the one closer
to the analog shape at 24 frequencies from 20 Hz to 20 kHz is kept
(`sec_design`):

- **matched** (Vicanek, "Matched Second Order Digital Filters", 2016):
  the analog poles, and zeros chosen so the gain is the analog gain at
  0 Hz, the Nyquist frequency and the band's own frequency. A cut is the
  boost turned upside down, exactly, so it is as close as the boost.
- **bilinear**, as most EQs, which wins for some shelves.

Measured (`test_bands.py`, 48 kHz, to 20 kHz): bells from 50 Hz to 10 kHz,
±12 dB, Q 0.5-4, within 0.7 dB of their analog shape; shelves from 50 Hz
to 6-8 kHz within 0.1 dB; the 9 dB bell at 15 kHz within 0.7 dB where the
bilinear one is 4.8 dB off. Never further than the bilinear design. A
high shelf above about 10 kHz is the weak case (up to a few dB at ±12 dB
or more); the line on the canvas always shows what plays, a drawing is
fitted as heard ([0006](0006-how-the-fit-reads-a-drawing.md)), and Linear
is exact.

Each section plays in **Simper's trapezoidal state-variable filter**,
set from the digital design (its poles and zeros through s = (z-1)/(z+1)),
because it stays well-behaved while its settings move. Every change
**glides over 10 ms**, a little each sample; a band switched on or off
glides from or to nothing; Output and Bypass glide too. So drawing,
dragging and automation never click (tested: a bell swept five octaves in
50 ms by automation stays smooth).

**Transparency where nothing is asked**: no band, Output at 0 dB - what
comes out is exactly what went in (bit for bit, tested); a bell or shelf
at 0 dB is not played at all; Bypass, once it has glided, is the plain
sound exactly.

**No delay.** Natural phase, as an analog EQ.

## Consequences

- A design is made only when a band, Amount or the sample rate changes.
- Not done: oversampling (ruled out), a dynamic EQ, mid/side.

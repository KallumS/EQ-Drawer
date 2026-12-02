# 0005. Linear: the bands' analog shape, exactly, as one long filter

Taken 2026-12-02. Stands.

## Decision

**Linear** (the Phase slider; Natural and Linear over the canvas) makes
the bands' analog shape - every band's, with Amount and Output - into one
linear-phase FIR, with Filter Drawer's machinery
([its 0004](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0004-natural-by-default-linear-to-choose.md)):
the gain at every frequency, back to time, centred, its outer tenth at
each end faded out (a Tukey window); **32768 samples** at 44.1 kHz and
above - 0.7 s at 48 kHz, as long as REAPER's fft allows - and 16384 at
22-24 kHz; run in 16 pieces of partitioned convolution; a new filter
crossfaded in over one piece. The delay - one piece plus half the filter,
18432 samples, **384 ms at 48 kHz** (418 at 44.1, 192 at 96) - is given to
REAPER, which makes up for it.

Filter Drawer's length and window were tried first (8192 samples, a
Blackman window over all of it) and were not transparent: a sabotage the
tests missed led to measuring low, narrow bands, and a −20 dB notch of
Q 8 at 40 Hz came out −7 dB, a 48 dB cut at 50 Hz 3-12 dB off. Measured in
Python over windows and lengths, the longest filter with the gentle taper
was best: that notch −19.3 dB, the cut within 0.1 dB. The taper is kept
over no window at all because a band ringing longer than the filter (Q 18
at 20 Hz) otherwise leaves a faint ripple everywhere else (0.01-0.025 dB);
with it, none.

No band (or Bypass): the filter is exactly a click, so the sound comes
through exactly, only later.

Measured: the analog shape within 0.1 dB from 100 Hz to 11 kHz at
24 kHz; the 40 Hz notch above; the 9 dB bell at 15 kHz exactly 9 dB at 48 kHz, and its analog
shape at 20 kHz; the filter symmetric about its middle, so every
frequency keeps its timing.

## Consequences

- The cost, as any linear-phase EQ's: the delay, and a little pre-echo
  before sharp sounds under steep cuts. The delay is long (0.4 s): fine on
  playback, which REAPER lines up, not for playing live through it -
  Natural is for that.
- Still beyond it: the very narrowest bands at the very bottom (Q 18 at
  20 Hz is 5-10 dB short of its peak), which would need a longer filter
  than REAPER's fft can make in one go.
- The fit fits the analog shape in Linear, and what plays in Natural:
  switching mode fits again, as one step ("Linear", "Natural").

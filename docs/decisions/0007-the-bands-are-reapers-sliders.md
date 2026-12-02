# 0007. The bands are REAPER's sliders, so each can be automated

Taken 2026-12-02. Stands.

## Decision

| | | |
| --- | --- | --- |
| 1 | Amount, 0-200% | the bells' and shelves' gain times this; the cuts stay |
| 2 | Output, ±24 dB | |
| 3 | Phase | Natural ([0004](0004-natural-matched-bands-no-delay.md)), Linear ([0005](0005-linear-the-analog-shape-exactly.md)) |
| 4 | Bypass | the plain sound, gliding there and back |
| 11 + 4b | Band b+1 Type | Off, Bell, Low Shelf, High Shelf, Low Cut 12/24/48, High Cut 12/24/48 |
| 12 + 4b | Band b+1 Frequency | 20 Hz-20 kHz, shaped in pitch (`:log=1000`) |
| 13 + 4b | Band b+1 Gain | −36 to +24 dB |
| 14 + 4b | Band b+1 Width | Q 0.1-18, shaped (`:log=1`) |

Twelve bands, 48 sliders: room for any drawing the fit makes sensibly,
and under REAPER's 64 so every one can be told by mask
(`slider_automate(2^(n-1))`), as the family does. The fit, the dots and the
panel write the sliders (`band_write`), telling REAPER only of those that
changed, so writing automation records them; automation moving a slider
is heard and drawn at once.

## Consequences

- The slider shapes need REAPER 6.74; EQ Drawer needs REAPER 7.
- Band numbers stay put: a fit from the bands there are keeps each band
  in its slot, so automation lanes keep meaning the same band. A fit from
  none sorts them by frequency.

# 0011. A band that hardly helps is taken back, and its stretch set aside

Taken 2026-12-03. Stands. Adds to 0006.

## Context

Kalibre's UAT drew a "smile" quickly with the Pencil. The stroke began a
few points in, so the drawing stood at 0 dB at 20 Hz, plunged to −35 dB at
21 Hz and climbed back to +4 dB by 30 Hz: a deep, narrow V no EQ band can
make. Then a lift, a dip of about 2 dB around 1 kHz and a lift of 4 dB at
the top. 1.0 kept three bands, all below 30 Hz, and left the dip and the
top as they were: 2.3 dB from the drawing on average, with Bands at 8.

`fit_add` puts each new band where the drawing is furthest from the total
at a single point. The V is always furthest, so each new band went there,
helped next to nothing, and the next one went there too, until all eight
were used; pruning then let five go. The broad differences, which a band
would follow easily, never had one.

## Decision

In `fit_run`, a band just added (and refined) that brings the total less
than `FIT_KEEP_ADD` (0.05 dB) closer is **taken back at once** - the bands
put back as they were - and the stretch it was meant for (`fit_jl` …
`fit_jr`, where the difference is over half its largest) is **set aside**
(`GSKIP`): the next band goes to the next-largest difference elsewhere. A
cut that hardly helps isn't tried again at that end (`cut_lo_tried`,
`cut_hi_tried`). At most 24 tries a fit.

0.05 dB, not `FIT_KEEP`'s 0.2: some bands help little when added and a lot
once the others move (the vowel's third peak; at 0.2 it ended 0.51 dB
away, at 0.05 exactly where 1.0 left it, 0.26). Pruning at 0.2 still lets
go of what isn't worth keeping at the end.

## Consequences

- The quick smile: seven bands, within 0.72 dB; the dip (a bell near
  650 Hz) and the top (near 14 kHz) followed within a dB. The other
  fifteen drawings fit as before.
- A test fits the UAT's own drawing (`tests/data/quick-smile.txt`);
  sabotages "never taken back" and "stretch not set aside" both make it
  fail.
- A fit can now try up to 24 bands, not 8: more time in REAPER on a
  jagged drawing. Only drawings with stretches no band can follow pay it.

# 0002. Tested outside REAPER, in the family's EEL2 interpreter

Taken 2026-12-02. Stands.

## Context

Audio Drawer wrote a strict EEL2 interpreter and a `gfx_` mock
([its 0002](https://github.com/KallumS/Audio-Drawer/blob/main/docs/decisions/0002-tested-in-an-eel2-interpreter.md));
Filter Drawer copied them. Audio Drawer's copy is the newer: since 1.0.1
it refuses numbers with an exponent, as REAPER does.

## Decision

Audio Drawer's `tests/eel.py` and `tests/gfx_mock.py`, with four
additions EQ Drawer needs, each from REAPER's documentation:

- `slider(i)`, read and assigned (`slider(i) = v`): the bands are sliders
  11 to 58, addressed by number.
- Slider shapes after the step (`0.1:log=1000`, REAPER 6.74+): the band
  frequency and width sliders are shaped for automation. Parsed and kept
  (`fx.sliders[n]["shape"]`).
- `slider_automate` records its mask (`fx.automated`), so a test can see
  REAPER is told when a band moves.
- `check.call` passes numbers through variables, since the stricter
  lexer refuses `1e-06`.

And one lint, `tools/case_check.py`: **EEL2 names ignore case**, so a
local `br` hides the global table `BR` inside its function. The first fit
was wrong for exactly that reason; the check runs before every suite.

## Consequences

- The sound is tested by putting a click through the real code and
  measuring what comes out with numpy; the window by drawing frames into
  a Pillow image and reading what was drawn.
- The interpreter is about a thousand times slower than REAPER: the
  suites take about four minutes. A full fit takes 0.5-4 s here.
- Not checked here: REAPER's compiler, LICE's drawing, the audio thread's
  timing, the CPU a fit or a design takes.

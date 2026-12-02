# 0008. Filter Drawer's tools, and a Bands tool after Photoshop's Direct Selection

Taken 2026-12-02. Stands.

## Decision

Filter Drawer's ten tools, keys and names
([its 0006](https://github.com/KallumS/Filter-Drawer/blob/main/docs/decisions/0006-photoshops-tools-for-a-curve.md)):
Move (V), Select (M), Pencil (N, the default), Brush (B), Line (U),
Eraser (E), Smooth (R), Smudge (Shift+R), Boost (O), Cut (Shift+O).

And **Bands (A)**, after Photoshop's Direct Selection tool, which moves a
path's anchor points: drag a band's dot in pitch and level (a cut's in
pitch only), scroll over it to make it wider or narrower, double-click a
dot to remove its band or the canvas to add a bell there, Delete to
remove the chosen one. While it is the tool, the chosen band's settings
show under the tools: its type (Bell, Low Shelf, High Shelf, Low Cut, High
Cut), a cut's slope (12, 24, 48 dB), Frequency, Gain, Width, Remove Band.
It sits first among the tools.

Menus: Filter Drawer's File, Edit, Transform, Shape (Smooth, Only Cuts,
Only Boosts), View; and **Bands**: Fit Again (Cmd/Ctrl+F), Fewer Bands,
More Bands, Remove Band, Remove All Bands. Left out of Shape: Roughen,
Steps and Ripple, which make detail a dozen bands would only smooth away.

## Consequences

- The menu bar's six titles tighten their spacing in a narrow window, so
  all fit at 200%.

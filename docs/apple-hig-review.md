# Review against Apple's Human Interface Guidelines: Foundations

EQ Drawer's window checked against the Foundations, as Good Idea's was
(its [`apple-hig-review.md`](https://github.com/KallumS/Good-Idea/blob/main/docs/apple-hig-review.md)),
Audio Drawer's and Filter Drawer's, with the family's choices
([0010](decisions/0010-apples-hig-in-a-jsfx-window.md)). A JSFX draws every
pixel of its window itself, so each guideline below is built, not switched
on, and `tests/test_ui.py` checks it on every state it draws (first open,
each tool, the Bands tool with no band, a bell and a cut chosen, each
library tab, a selection, Linear, Bypass, the spectrum showing, a warning,
a tooltip, 125%, 150%, 200%, and three window sizes at 100% and 200% with
a band chosen).

## Met

| Guideline | How |
| --- | --- |
| **Accessibility, Dark Mode: contrast** | Every line of text is at least 7:1 on what is under it, measured in the test from the pixels behind each line: body `#DDE1E7`, secondary `#B0B6C0` (7.4:1 on the ground), warnings `#FF9E96`, the ink `#14171C` on every button. Frequencies and dB are written beside the canvas, not on it, where the spectrum would lower their contrast. |
| **Accessibility, Typography: larger text** | **View > Text Size** 100%, 125%, 150%, 200%, and Cmd+= / Cmd+- / Cmd+0 (Ctrl on Windows). Saved with the project. Every size goes through `px()`, which also takes the retina scale. |
| **Typography: default size** | 13 points. |
| **Accessibility: control size and spacing** | Every control 28 points tall, 12 apart (the Natural and Linear pair 2 apart, as a segmented control). A button is never narrower than its label. |
| **Accessibility: the keyboard alone** | Tab and Shift+Tab round every control; Return or Space presses; Left and Right move a slider. The focus ring is the near-white `#F2F4F7`, not the yellow. Every tool and command also has a key. |
| **Accessibility, Color: more than colour alone** | A chosen button is told by its yellow (the bar under its label went on 2026-12-22, by choice, 0012). The loaded library EQ has a yellow edge and a yellow thumbnail. The chosen band's dot is near-white *and* ringed. Spectrum's tooltip says which grey is which. |
| **Layout: nothing important at the bottom** | The message sits at the top; the status line under the canvas only repeats where the pointer is, the band under it, how many bands and how close, the delay and the selection. |
| **Layout: adapting to the window** | Rows of buttons wrap; below a width the library goes, below another the canvas runs across the top with the tools under it, each panel scrolling. Nothing runs off the window at 100% or 200% (tested). |
| **Accessibility: avoid time-boxed elements** | A message stays until **Dismiss**, or a newer one. |
| **Feedback** | Controls change on hover and press; a band's dot lightens under the pointer; the brush's size is drawn round the pointer; every stroke is heard as it is drawn (a quick fit every few frames) and fitted fully when let go; the yellow line is what is heard, the grey one what was drawn; the status line says how close they are; the spectrum shows what comes in and what goes out. |
| **Sound** | Nothing plays by itself: the effect only shapes what the track plays. **Bypass** (Space) compares with the plain sound, gliding. Every change glides (Natural) or crossfades (Linear), so nothing clicks. Natural adds no delay. |
| **Writing** | Buttons and menu items in title-style capitals; sentence case and full stops in hints and messages (tested); curly quotes and apostrophes, em dashes, a real minus sign in −12 dB. Messages say what happened, then what to do: "Your library is full. Right-click an EQ in Mine to replace it or remove it." |
| **Menus** | The system's own (`gfx_showmenu`), with shortcuts, greyed where they cannot act (Remove Band with none chosen), Show Spectrum and the text size ticked. Cmd on a Mac, Ctrl elsewhere. The six titles tighten in a narrow window so all fit at 200%. |
| **Undo** | Every stroke, band move and command is one named step ("Undo Brush", "Undo Move Band"), the drawing and the bands together, 64 kept; Cmd+Z and Cmd+Shift+Z; Esc during a drag puts it back. |
| **Esc** | Lets go of the focus first, then a drag, then the selection, then the chosen band, then the message. |
| **Dark Mode** | Always dark: allowed for apps built around media, and the house scheme. |
| **Privacy** | Nothing is collected or sent. The drawing is kept in the project; the bands are REAPER's sliders. |

## Not met, because a JSFX can't

- **VoiceOver, Voice Control, Switch Control**: a JSFX window is a picture
  to the system.
- **Dynamic Type, Increase Contrast, Reduce Motion**: cannot be read. Text
  Size and the 7:1 colours stand in. The spectrum moves while sound plays;
  View > Show Spectrum (or the Spectrum button) stops it.
- **The system font**: a JSFX names a face; Arial is used everywhere.
- **The window's title and smallest size** are REAPER's.
- **Right to left**: English only; frequency runs low to high, left to
  right, as on every EQ.

## Not relevant

Materials, app icons, SF Symbols, images, spatial layout, immersive
experiences.

## Unverified in REAPER

- Whether REAPER hands Cmd+= and Cmd+- to the window (View > Text Size does
  the same either way).
- How LICE's Arial at 13 compares with the test's Liberation Sans (the same
  metrics, so the same layout, but not the same pixels).
- That `slider_automate` from the window records automation as REAPER's own
  sliders do.
- The fit's pause when a stroke ends: 0.5-4 s in the interpreter, so a
  few to a few tens of milliseconds in REAPER, but not measured there.

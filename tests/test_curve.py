"""The drawing: points and frequencies, every edit and brush by what it
promises. (The bands, the fit, the history and the library are in
test_bands.py.)

    python3 tests/test_curve.py
"""

import math

import check as C
from check import call, curve, set_curve

fx = C.load(srate=24000.0)
vm = fx.vm
N = int(vm["NPTS"])
PO = (N - 1) / math.log2(1000)       # points an octave


def pt(f):
    """The point for f Hz."""
    return math.log(f / 20) / math.log(1000) * (N - 1)


def at(f):
    """The curve at f Hz."""
    u = pt(f)
    i = int(u)
    c = curve(fx)
    return c[i] if i >= N - 1 else c[i] + (c[i + 1] - c[i]) * (u - i)


def ramp():
    """-30 dB at the bottom to +18 at the top: every point different."""
    set_curve(fx, [-30 + 48 * i / (N - 1) for i in range(N)])


# --------------------------------------------------------------------------
# Points and frequencies

C.eq(int(vm["NPTS"]), 1024, "1024 points")
C.near(call(fx, "pt_freq", 0), 20, 1e-9, "The first point is 20 Hz")
C.near(call(fx, "pt_freq", N - 1), 20000, 1e-6, "The last is 20 kHz")
C.near(call(fx, "pt_freq", call(fx, "freq_pt", 440)), 440, 1e-9, "freq_pt and pt_freq undo each other")
C.near(call(fx, "per_oct"), PO, 1e-9, "About 102.65 points an octave")
C.near(call(fx, "pt_freq", call(fx, "freq_pt", 1000) + call(fx, "per_oct")), 2000, 1e-6, "An octave of points doubles the frequency")
ramp()
C.near(call(fx, "curve_at", -5), -30, 1e-9, "Below 20 Hz the curve holds its first value")
C.near(call(fx, "curve_at", N + 5), 18, 1e-9, "Above 20 kHz its last")
C.near(call(fx, "curve_at", 10.5), (curve(fx)[10] + curve(fx)[11]) / 2, 1e-9, "Between points it is a straight line")

# --------------------------------------------------------------------------
# Edits

vm["curve_dirty"] = 0
call(fx, "op_flat", 0, N)
C.ok(all(v == 0 for v in curve(fx)), "Flatten: 0 dB everywhere")
C.eq(vm["curve_dirty"], 1.0, "Every edit marks the drawing changed, so the bands are fitted to it again")

ramp()
call(fx, "op_set", 0, N, 99)
C.eq(max(curve(fx)), 24.0, "Nothing goes above +24 dB")
call(fx, "op_set", 0, N, -99)
C.eq(min(curve(fx)), -36.0, "Nothing below the floor, -36 dB")

ramp()
before = curve(fx)
call(fx, "op_invert", 100, 200)
c = curve(fx)
C.ok(c[150] == -before[150] and c[50] == before[50], "Upside Down: boosts become cuts, only in the range")

ramp()
call(fx, "op_reverse", 0, N)
c = curve(fx)
C.ok(abs(c[0] - 18) < 1e-9 and abs(c[N - 1] + 30) < 1e-9, "Reverse: lows become highs")

set_curve(fx, [6.0] * N)
call(fx, "op_scale", 0, N, 2)
C.ok(all(v == 12 for v in curve(fx)), "Deeper: twice as many dB")
call(fx, "op_scale", 0, N, 0.25)
C.ok(all(v == 3 for v in curve(fx)), "Shallower")
call(fx, "op_offset", 0, N, -3)
C.ok(all(v == 0 for v in curve(fx)), "Down 3 dB")

ramp()
call(fx, "op_center", 0, N)
C.near(sum(curve(fx)) / N, 0, 1e-9, "Center on 0 dB: the average is 0")
C.near(curve(fx)[N - 1] - curve(fx)[0], 48, 1e-9, "and the shape is kept")

set_curve(fx, [6.0 if i % 2 else -6.0 for i in range(N)])
call(fx, "op_only_cuts", 0, N)
C.ok(max(curve(fx)) == 0 and min(curve(fx)) == -6, "Only Cuts: the boosts go, the cuts stay")
set_curve(fx, [6.0 if i % 2 else -6.0 for i in range(N)])
call(fx, "op_only_boosts", 0, N)
C.ok(min(curve(fx)) == 0 and max(curve(fx)) == 6, "Only Boosts")

# Up an Octave: what was at 1 kHz is now at 2 kHz
set_curve(fx, lambda f: 12 * math.exp(-(math.log2(f / 1000) / 0.1) ** 2))
call(fx, "op_shift", 0, N, PO)
C.near(at(2000), 12, 0.3, "Up an Octave: the bump at 1 kHz is at 2 kHz")
C.near(at(1000), 0, 0.1, "and has left 1 kHz")
call(fx, "op_shift", 0, N, -2 * PO)
C.near(at(500), 12, 0.3, "Down an Octave twice from there: at 500 Hz")
ramp()
call(fx, "op_shift", 0, N, 50)
C.ok(all(abs(v + 30) < 1e-9 for v in curve(fx)[:50]), "The open edge holds the nearest value")

set_curve(fx, [12.0 if i % 2 else -12.0 for i in range(N)])
call(fx, "op_smooth", 200, 400)
c = curve(fx)
C.ok(max(abs(v) for v in c[220:380]) < 1.5, "Smooth calms a jagged curve")
C.eq(c[100], -12.0, "only in the range")
set_curve(fx, [12.0 if i == 500 else 0.0 for i in range(N)])
call(fx, "op_smooth", 0, N)
r = int(PO / 6)
C.ok(curve(fx)[500 + r + 5] > 0, "Smooth runs twice: a spike spreads twice the third of an octave")
C.eq(curve(fx)[500 + 2 * r + 1], 0.0, "and no further")

# The right handle: spread wider, squeeze narrower
set_curve(fx, lambda f: 12 if 400 <= f < 800 else 0)
a, b = round(pt(400)), round(pt(800))
e = call(fx, "op_resize", a, b, 2 * (b - a))
C.eq(int(e), a + 2 * (b - a), "Spread twice as wide: it ends twice as far up")
C.near(at(1500), 12, 1e-9, "the boost now reaches to 1.6 kHz")
C.near(at(1700), 0, 1e-9, "and stops there")
call(fx, "op_resize", a, int(e), (b - a) / 2)
C.near(at(500), 12, 1e-9, "Squeezed to half: 400 to 566 Hz")
C.near(at(600), 0, 1e-9, "and flat above it")
C.eq(curve(fx)[N - 1], 0.0, "what was above follows on, the top holding its last value")
ramp()
old = curve(fx)
e = call(fx, "op_resize", 200, 300, 50)
C.eq(curve(fx)[int(e) + 10], old[310], "everything above the selection follows it exactly")

# Move: a selection, and everything
set_curve(fx, lambda f: 12 if 400 <= f < 800 else 0)
call(fx, "snap_begin")
na = call(fx, "op_move_from", a, b, PO, -3)
C.eq(int(na), a + round(PO), "Move: the selection starts an octave up")
C.near(at(1000), 9, 1e-9, "moved up an octave and down 3 dB")
C.near(at(500), 0, 1e-9, "leaving flat behind")
call(fx, "op_move_from", a, b, 5000, 0)
C.eq(curve(fx)[N - 1], 12.0, "A move stops at the top")
set_curve(fx, lambda f: 12 if 400 <= f < 800 else 0)
call(fx, "snap_begin")
call(fx, "op_move_all", -PO, 6)
C.near(at(300), 18, 1e-9, "Move everything: down an octave and up 6 dB")
C.near(at(20), 6, 1e-9, "the ends hold")

# Copy and Paste: stretched to fit
set_curve(fx, lambda f: 12 if 400 <= f < 800 else 0)
call(fx, "op_copy", a, b)
C.eq(int(vm["clen"]), b - a, "Copy keeps the selection")
call(fx, "op_flat", 0, N)
call(fx, "op_paste_into", round(pt(2000)), round(pt(8000)))
C.near(at(4000), 12, 1e-9, "Paste Into: stretched over two octaves")
C.near(at(1000), 0, 1e-9, "nowhere else")

# --------------------------------------------------------------------------
# Brushes

set_curve(fx, [0.0] * N)
call(fx, "brush_pencil", 100, -12, 300, 12)
c = curve(fx)
C.near(c[200], 0, 1e-9, "Pencil: a straight line between two points")
C.eq(c[100], -12.0, "from the first")
C.eq(c[300], 12.0, "to the last")
C.eq(c[99], 0.0, "and nothing outside")
call(fx, "brush_pencil", 400, 6, 400, 6)
C.eq(curve(fx)[400], 6.0, "Pencil: a single point")

set_curve(fx, [0.0] * N)
call(fx, "brush_toward", 500, 20, 12, 1)
c = curve(fx)
C.near(c[500], 12, 1e-9, "Brush at full strength reaches the pointer's level in the middle")
C.ok(0 < c[510] < 12, "softer toward its edge")
C.eq(c[520], 0.0, "and nothing from its edge on")
call(fx, "brush_toward", 500, 20, 0, 0.5)
C.near(curve(fx)[500], 6, 1e-9, "At half strength, half way")

set_curve(fx, [0.0] * N)
call(fx, "brush_gain", 500, 20, 1, 1)
C.near(curve(fx)[500], 1.5, 1e-9, "Boost: 1.5 dB a dab at full strength")
call(fx, "brush_gain", 500, 20, 1, 0)
call(fx, "brush_gain", 500, 20, 1, 0)
C.near(curve(fx)[500], -1.5, 1e-9, "Cut")

set_curve(fx, [12.0 if i % 2 else -12.0 for i in range(N)])
call(fx, "brush_blur", 500, 40, 1)
C.ok(abs(curve(fx)[500]) < 2, "Smooth under the brush")
C.eq(abs(curve(fx)[300]), 12.0, "not elsewhere")

set_curve(fx, lambda f: 12 * math.exp(-(math.log2(f / 1000) / 0.1) ** 2))
p = pt(1000)
call(fx, "brush_smudge", round(p) + 20, 40, 20, 0, 1)
C.near(curve(fx)[round(p) + 20], 12 * math.exp(-(math.log2(call(fx, "pt_freq", round(p)) / 1000) / 0.1) ** 2), 1e-6,
       "Smudge pushes the bump along with the pointer: what was under it is now where it went")
b4 = curve(fx)[round(p)]
call(fx, "brush_smudge", round(p), 40, 0, 6, 1)
C.near(curve(fx)[round(p)], b4 + 6, 1e-6, "and up, as far as the pointer went")

C.done()

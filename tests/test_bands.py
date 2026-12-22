"""The bands: their analog shapes, the digital filters that play them in
Natural against those shapes, the fit on many drawings, the bands as
REAPER's sliders, the history, the library, thumbnails.

    python3 tests/test_bands.py
"""

import math

import check as C
from check import call, curve, set_curve, bands, set_band

SR = 48000.0
fx = C.load(srate=SR)
vm = fx.vm
N = 1024


def ana(t, f0, g, q, f):
    return call(fx, "band_ana_db", t, f0, g, q, f)


def bell(f, fc, g, w):
    return g * math.exp(-(math.log2(f / fc) / w) ** 2)


def clear():
    for b in range(12):
        vm[f"slider{11 + 4 * b}"] = 0


def fit(shape, scratch=1, passes=12):
    set_curve(fx, shape)
    if scratch:
        clear()
    call(fx, "fit_run", scratch, passes)
    return bands(fx)


def kinds(bs):
    return sorted(t for _, t, _, _, _ in bs)


# --------------------------------------------------------------------------
# The analog shapes every EQ draws

C.near(ana(1, 1000, 9, 1, 1000), 9, 1e-9, "A bell: its gain at its frequency")
C.near(ana(1, 1000, 9, 1, 250), ana(1, 1000, 9, 1, 4000), 1e-9, "the same two octaves either side")
C.ok(ana(1, 1000, 9, 4, 1400) < ana(1, 1000, 9, 1, 1400), "a higher Q is narrower")
C.near(ana(1, 1000, -9, 1, 700), -ana(1, 1000, 9, 1, 700), 1e-9, "a cut is the boost upside down")
C.near(ana(2, 200, 6, 0.707, 10), 6, 0.01, "A low shelf: its gain far below its frequency")
C.near(ana(2, 200, 6, 0.707, 200), 3, 1e-9, "half of it at its frequency")
C.near(ana(2, 200, 6, 0.707, 10000), 0, 0.001, "nothing far above")
C.near(ana(3, 5000, -8, 0.707, 20000 * 10), -8, 0.01, "A high shelf: its gain far above")
C.near(ana(3, 5000, -8, 0.707, 5000), -4, 1e-9, "half at its frequency")
for t, slope, name in ((4, 12, "12"), (5, 24, "24"), (6, 48, "48")):
    C.near(ana(t, 100, 0, 0.707, 100), -3, 0.02, f"A low cut, {name} dB an octave: 3 dB down at its frequency")
    C.near(ana(t, 100, 0, 0.707, 25) - ana(t, 100, 0, 0.707, 12.5), slope, 0.2, f"falling {name} dB an octave below it")
    C.near(ana(t, 100, 0, 0.707, 2000), 0, 0.01, "untouched above")
for t, slope in ((7, 12), (8, 24), (9, 48)):
    C.near(ana(t, 5000, 0, 0.707, 5000), -3, 0.02, f"A high cut, {slope} dB an octave: 3 dB down at its frequency")
    C.near(ana(t, 5000, 0, 0.707, 20000) - ana(t, 5000, 0, 0.707, 40000), slope, 0.3, f"falling {slope} dB an octave above it")
C.near(ana(4, 100, 0, 2, 100), 20 * math.log10(2), 1e-6, "A 12 dB cut's Q is a bump at its corner: Q 2 is 6 dB up")

# --------------------------------------------------------------------------
# Natural: the digital filters, against the analog shape


def dig_db(t, f0, g, q, f):
    n = int(call(fx, "band_design", vm["DSC"], t, f0, g, q))
    p1 = math.sin(math.pi * f / SR) ** 2
    return sum(10 * math.log10(max(call(fx, "bq_mag2", vm["DSC"] + k * vm["SECW"], p1), 1e-15)) for k in range(n))


def stray(t, f0, g, q, top=20000):
    """The most a band's digital filter strays from its analog shape, in
    dB, from 20 Hz to top, where the shape is no more than 24 dB down."""
    fs = [20 * (top / 20) ** (i / 47) for i in range(48)]
    return max(abs(dig_db(t, f0, g, q, f) - ana(t, f0, g, q, f)) for f in fs if ana(t, f0, g, q, f) > -24)


worst = 0
for f0 in (50, 200, 1000, 3000, 6000, 10000):
    for g in (-12, -6, 6, 12):
        for q in (0.5, 1, 2, 4):
            worst = max(worst, stray(1, f0, g, q))
C.ok(worst < 0.8, f"Natural: every bell from 50 Hz to 10 kHz, ±12 dB, Q 0.5 to 4, keeps its analog shape to 20 kHz ({worst:.2f} dB at most)")
worst = 0
for f0 in (50, 200, 1000, 3000, 8000):
    for g in (-12, -6, 6, 12):
        worst = max(worst, stray(2, f0, g, 0.707))
C.ok(worst < 0.2, f"every low shelf, 50 Hz to 8 kHz ({worst:.2f} dB at most)")
worst = 0
for f0 in (50, 200, 1000, 3000, 6000):
    for g in (-12, -6, 6, 12):
        worst = max(worst, stray(3, f0, g, 0.707))
C.ok(worst < 0.2, f"every high shelf, 50 Hz to 6 kHz ({worst:.2f} dB at most)")
worst = max(stray(t, f0, 0, 0.707) for t in (4, 5, 6, 7, 8, 9) for f0 in (30, 100, 1000, 5000, 12000))
C.ok(worst < 1.7, f"every cut, 30 Hz to 12 kHz, keeps its shape where it is less than 24 dB down ({worst:.2f} dB at most)")

# a bell high up: where an ordinary (bilinear) EQ squashes it
f0, g, q = 15000, 9, 1
call(fx, "bq_bilinear", 1, f0, g, q)
d = vm["DSC"] + 4 * vm["SECW"]
call(fx, "bq_store", d, vm["mb0"], vm["mb1"], vm["mb2"], vm["ma1"], vm["ma2"])
bil_stray = call(fx, "bq_stray", d, 1, f0, g, q)
C.ok(stray(1, f0, g, q) < 0.8 and bil_stray > 4,
     f"A 9 dB bell at 15 kHz: within {stray(1, f0, g, q):.2f} dB of its analog shape, where a bilinear one strays {bil_stray:.1f} dB")
for t, f0, g, q in ((1, 12000, 6, 0.7), (2, 3000, -9, 0.7), (3, 10000, 6, 0.707), (3, 16000, -10, 0.707), (1, 18000, -12, 2)):
    call(fx, "bq_bilinear", t, f0, g, q)
    call(fx, "bq_store", d, vm["mb0"], vm["mb1"], vm["mb2"], vm["ma1"], vm["ma2"])
    b_ = call(fx, "bq_stray", d, t, f0, g, q)
    C.ok(stray(t, f0, g, q, top=call(fx, "min", 20000, 0.49 * SR)) <= b_ + 1e-9,
         f"Natural is never further from the analog shape than the bilinear design (type {t} at {f0} Hz)")
# a cut is exactly the boost upside down
C.near(dig_db(1, 9000, -7, 1.5, 12000) + dig_db(1, 9000, 7, 1.5, 12000), 0, 1e-9, "A digital cut is exactly the boost turned upside down")
C.near(dig_db(3, 9000, -7, 0.7, 15000) + dig_db(3, 9000, 7, 0.7, 15000), 0, 1e-9, "a shelf's too")

# --------------------------------------------------------------------------
# What the window shows is what plays

clear()
set_band(fx, 0, 1, 1000, 6, 1)
set_band(fx, 1, 8, 9000, 0, 0.707)
call(fx, "resp_update")
k = round(math.log(1000 / 20) / math.log(1000) * (N - 1))
f = call(fx, "pt_freq", k)
C.near(vm.mem[int(vm["RESP"]) + k], dig_db(1, 1000, 6, 1, f) + dig_db(8, 9000, 0, 0.707, f), 1e-9, "The line on the canvas is the bands' total, as played (Natural)")
vm["slider1"] = 50
call(fx, "resp_update")
C.near(vm.mem[int(vm["RESP"]) + k], dig_db(1, 1000, 3, 1, f) + dig_db(8, 9000, 0, 0.707, f), 1e-9, "Amount 50%: the bell half as deep, the cut as it was")
vm["slider1"] = 100
vm["slider3"] = 1
call(fx, "resp_update")
C.near(vm.mem[int(vm["RESP"]) + k], ana(1, 1000, 6, 1, f) + ana(8, 9000, 0, 0.707, f), 1e-9, "In Linear, the analog shape")
vm["slider3"] = 0

# --------------------------------------------------------------------------
# The fit: drawings become bands as an engineer would set them

bs = fit(lambda f: 0)
C.eq(bs, [], "A flat drawing: no bands")

bs = fit(lambda f: bell(f, 1000, 9, 0.5))
C.ok(kinds(bs) == [1] and abs(bs[0][2] / 1000 - 1) < 0.1 and abs(bs[0][3] - 9) < 1.5,
     f"A hump drawn at 1 kHz: one bell there {bs}")
C.ok(vm["fit_rms"] < 0.5, f"within half a dB of the drawing on average ({vm['fit_rms']:.2f})")

bs = fit(lambda f: -6 + 12 * math.log(f / 20) / math.log(1000))
C.ok(len(bs) <= 3 and vm["fit_rms"] < 0.2, f"A tilt: a shelf at each end {kinds(bs)} ({vm['fit_rms']:.2f} dB)")

bs = fit(lambda f: 6 / (1 + (f / 100) ** 2) + 6 * (f / 8000) ** 2 / (1 + (f / 8000) ** 2) + bell(f, 700, -4, 1))
C.ok(2 in kinds(bs) and 3 in kinds(bs) and 1 in kinds(bs) and len(bs) <= 4,
     f"A smile: a low shelf, a dip and a high shelf {bs}")

bs = fit(lambda f: -36 if f < 60 else 0)
C.ok(kinds(bs) == [6] and abs(math.log2(bs[0][2] / 60)) < 1 / 6,
     f"A wall drawn down to the floor at 60 Hz: one low cut, 48 dB an octave, there {bs}")
bs = fit(lambda f: -36 if f > 3500 else 0)
C.ok(kinds(bs) == [9] and abs(math.log2(bs[0][2] / 3500)) < 1 / 6, f"and at 3.5 kHz, a high cut {bs}")
bs = fit(lambda f: -36 if f < 300 or f > 3500 else 0)
C.ok(kinds(bs) == [6, 9], f"Telephone, drawn: a low and a high cut, and nothing else {bs}")
bs = fit(lambda f: -36 if f < 300 or f > 3500 else bell(f, 1500, 6, 0.5))
C.ok(kinds(bs) == [1, 6, 9] and abs(math.log2(bs[1][2] / 1500)) < 0.1 and abs(bs[1][3] - 6) < 1,
     f"Telephone with a hump at 1.5 kHz: the two cuts and one bell, no bells piled at the walls {bs}")
bs = fit(lambda f: -36 if f < 100 else 4)
C.ok(kinds(bs) == [3, 6], f"A wall at 100 Hz with the rest 4 dB up: a cut and a shelf {bs}")
bs = fit(lambda f: -36 if f < 100 else -12)
C.ok(kinds(bs) == [3, 6] and abs(math.log2(bs[1][2] / 100)) < 0.25,
     f"A wall at 100 Hz with the rest at −12 dB: the cut's corner where the drawing levels off, and a shelf {bs}")
bs = fit(lambda f: -36 if f < 200 else -6 + bell(f, 300, 8, 0.3))
C.ok(len(bs) <= 3 and 6 in kinds(bs) and vm["fit_rms"] < 0.8 and all(abs(g) <= 9 for _, _, _, g, _ in bs),
     f"A wall with a hump right beside it: the cut's corner leaves the hump alone {bs} ({vm['fit_rms']:.2f} dB)")
bs = fit(lambda f: max(-36, min(0, -24 * math.log2(100 / f))))
C.ok(kinds(bs) == [5] and abs(math.log2(bs[0][2] / 100)) < 0.35,
     f"A slope of 24 dB an octave down to the floor: a 24 dB low cut {bs}")

bs = fit(lambda f: 6 * math.sin(math.log2(f / 20) * 2))
C.ok(vm["fit_rms"] < 0.5 and len(bs) <= 8, f"A wave across the whole range: within half a dB with 8 bands or fewer ({vm['fit_rms']:.2f}, {len(bs)})")
C.ok(all(q <= 8.0001 for _, t, _, _, q in bs if t == 1) and all(abs(g) <= 9.01 for _, _, _, g, _ in bs),
     "the fit's bells no narrower than Q 8, and no taller than the drawing reaches")

# What a tall, narrow bell costs: as much as being half a dB further from
# the whole drawing for 21 dB at Q 8 (0006). From 1.0 to 1.0.1 it cost
# nothing: the constant and the fit's running total were one name in EEL2.
cost = call(fx, "fit_rms_of", call(fx, "fit_cost", 1, 21, 8))
C.near(cost, 0.5, 0.02, f"after a fit, a 21 dB bell of Q 8 costs about half a dB ({cost:.3f})")
C.ok(call(fx, "fit_cost", 1, 9, 2) < call(fx, "fit_cost", 1, 9, 8), "a narrower bell costs more")
C.eq(call(fx, "fit_cost", 3, 9, 0.707), 0, "a shelf costs nothing")

bs = fit(lambda f: bell(f, 2000, -20, 0.04))
C.ok(bs and all(q <= 8.0001 for _, t, _, _, q in bs if t == 1), f"A very narrow notch: the fit's bell no narrower than Q 8 {bs}")

vowel = lambda f: -6 + bell(f, 800, 12, 0.3) + bell(f, 1150, 9, 0.25) + bell(f, 2900, 8, 0.2)
bs = fit(vowel)
C.ok(vm["fit_rms"] < 0.5, f"A vowel's three peaks: within half a dB ({vm['fit_rms']:.2f})")

vm["fit_max"] = 3
bs = fit(lambda f: 6 * math.sin(math.log2(f / 20) * 2))
C.ok(len(bs) <= 3, f"Bands set to 3: the fit uses three at most ({len(bs)})")
vm["fit_max"] = 8

# A quick stroke (Kalibre's UAT, 3 December): its first points not drawn,
# so a deep V at 21 Hz no band can make, then a lift, a dip about 1 kHz
# and a lift at the top. 1.0 spent every band on the V and kept three; the
# dip and the top were left as they were (2.3 dB from the drawing).
import os
quick = [float(l) for l in open(os.path.join(os.path.dirname(__file__), "data", "quick-smile.txt")) if not l.startswith("#")]
bs = fit(quick)
call(fx, "resp_update")


def heard_at(fr):
    k = round(math.log(fr / 20) / math.log(1000) * (N - 1))
    return vm.mem[int(vm["RESP"]) + k] - quick[k]


C.ok(all(abs(heard_at(fr)) < 1 for fr in (500, 700, 1000, 1500)), f"A quick smile: its dip about 1 kHz followed, within 1 dB {bs}")
C.ok(all(abs(heard_at(fr)) < 1 for fr in (6000, 9000, 12000)), "and its lift at the top")
C.ok(vm["fit_rms"] < 1.0, f"within 1 dB of the drawing on average, where 1.0 was 2.3 ({vm['fit_rms']:.2f})")

# a small change to the drawing changes the bands a little
bs0 = fit(lambda f: 6 / (1 + (f / 100) ** 2) + bell(f, 700, -4, 1) + bell(f, 4000, 5, 0.7))
c = curve(fx)
set_curve(fx, [v + (1.0 if 600 <= 20 * 1000 ** (i / (N - 1)) <= 800 else 0) for i, v in enumerate(c)])
call(fx, "fit_run", 0, 12)
bs1 = bands(fx)
C.ok([b for b, *_ in bs0] == [b for b, *_ in bs1] and all(abs(math.log2(a[2] / b[2])) < 0.25 for a, b in zip(bs0, bs1)),
     f"A small change: the same bands, nudged {bs0} -> {bs1}")

# a hump rubbed out: its band goes
bs0 = fit(lambda f: bell(f, 200, 6, 0.4) + bell(f, 3000, -6, 0.4))
set_curve(fx, lambda f: bell(f, 200, 6, 0.4))
call(fx, "fit_run", 0, 12)
bs1 = bands(fx)
C.ok(len(bs0) == 2 and len(bs1) == 1 and abs(math.log2(bs1[0][2] / 200)) < 0.2,
     f"A hump rubbed out of the drawing: its band is let go, the other kept {bs0} -> {bs1}")

# Natural fits what is heard; Linear the analog shape
air = lambda f: 8 * (f / 12000) ** 2 / (1 + (f / 12000) ** 2)
fit(air)
nat = vm["fit_rms"]
call(fx, "fit_measure")
C.near(vm["fit_rms"], nat, 0.01, "fit_measure agrees with the fit")
vm["slider3"] = 1
fit(air)
C.ok(nat < 0.5 and vm["fit_rms"] < 0.5, f"Air drawn up to 20 kHz: matched as heard in Natural ({nat:.2f}) and in Linear ({vm['fit_rms']:.2f})")
vm["slider3"] = 0

# at a low sample rate, nothing over the Nyquist frequency counts
fx24 = C.load(srate=24000.0)
set_curve(fx24, lambda f: bell(f, 2000, 6, 0.6) + (12 if f > 13000 else 0))
call(fx24, "fit_run", 1, 12)
C.ok(all(f < 12000 for _, _, f, _, _ in bands(fx24)), f"At 24 kHz, drawing above 12 kHz is not chased {bands(fx24)}")

# --------------------------------------------------------------------------
# The bands are REAPER's sliders

clear()
fx.automated.clear()
call(fx, "band_write", 2, 1, 440, -3.5, 2)
n = 11 + 4 * 2
C.eq([vm[f"slider{n + k}"] for k in range(4)], [1.0, 440.0, -3.5, 2.0], "band_write sets the band's four sliders")
C.eq(sorted(fx.automated), sorted(2 ** (n - 1 + k) for k in range(4)), "and tells REAPER each one moved (for automation)")
fx.automated.clear()
call(fx, "band_write", 2, 1, 440, -3.5, 2)
C.eq(fx.automated, [], "a slider that did not change is not sent again")
call(fx, "band_write", 2, 1, 99999, 99, 99)
C.eq([vm[f"slider{n + k}"] for k in range(1, 4)], [20000.0, 24.0, 18.0], "kept inside their ranges")
call(fx, "band_off", 2)
C.eq(bands(fx), [], "band_off: the band is Off")
C.eq(int(fx.sliders[12]["default"]), 1000, "A band's frequency slider starts at 1 kHz")
C.eq(fx.sliders[12]["shape"], "log", "and is shaped in pitch (log) for automation")
C.eq(fx.sliders[11]["opts"][1:4], ["Bell", "Low Shelf", "High Shelf"], "Its type is named in REAPER")
C.eq(len([n for n in fx.sliders if 11 <= n <= 58]), 48, "12 bands, four sliders each")

# --------------------------------------------------------------------------
# History: the drawing and the bands together

clear()
set_curve(fx, [0.0] * N)
call(fx, "hist_reset", '"New"')
set_curve(fx, lambda f: bell(f, 500, 6, 0.5))
call(fx, "fit_run", 1, 12)
call(fx, "hist_push", '"Pencil"')
b1 = bands(fx)
c1 = curve(fx)
set_band(fx, 5, 3, 8000, 4, 0.707)
call(fx, "curve_from_resp")
call(fx, "hist_push", '"Move Band"')
C.eq(vm.getstr(call(fx, "undo_name")), "Move Band", "Undo names the last step")
call(fx, "hist_undo")
C.ok(bands(fx) == b1 and curve(fx) == c1, "Undo puts back the drawing and the bands")
call(fx, "hist_undo")
C.ok(bands(fx) == [] and max(abs(v) for v in curve(fx)) == 0, "to the start")
call(fx, "hist_redo")
call(fx, "hist_redo")
C.ok(any(t == 3 for _, t, *_ in bands(fx)), "Redo")
for k in range(100):
    set_curve(fx, [k / 10] * N)
    call(fx, "hist_push", f'"Step {k}"')
C.eq(int(vm["hist_n"]), 64, "64 steps are kept")
n = 0
while call(fx, "hist_undo"):
    n += 1
C.eq(n, 63, "63 undos from the newest")
C.near(curve(fx)[0], 3.6, 1e-9, "back to the oldest kept")

# --------------------------------------------------------------------------
# The library

LIBN = int(vm["LIBN"])
C.eq(LIBN, 18, "18 EQs in the library")
names = [vm.getstr(int(vm["S_LIBNAME"]) + k) for k in range(LIBN)]
C.eq(len(set(names)), LIBN, "each with its own name")
C.ok(all(vm.getstr(int(vm["S_LIBHINT"]) + k).endswith(".") for k in range(LIBN)), "each with a hint, a full sentence")


def load(name):
    call(fx, "lib_load", names.index(name))
    return bands(fx)


C.eq(load("Flat"), [], "Flat: no bands")
C.ok(max(abs(v) for v in curve(fx)) == 0, "and a flat drawing")
C.eq([(t, f) for _, t, f, _, _ in load("Low Cut")], [(5, 80.0)], "Low Cut: 24 dB an octave under 80 Hz")
C.eq([(t, f) for _, t, f, _, _ in load("High Cut")], [(8, 12000.0)], "High Cut: 24 dB an octave over 12 kHz")
C.eq([(t, f) for _, t, f, _, _ in load("Subsonic")], [(6, 30.0)], "Subsonic: 48 dB an octave under 30 Hz")
C.eq([(t, f, g) for _, t, f, g, _ in load("Air")], [(3, 10000.0, 4.0)], "Air: a 4 dB high shelf at 10 kHz")
C.eq(sorted(t for _, t, *_ in load("Telephone")), [1, 5, 8], "Telephone: two cuts and a bell")
bs = load("Kick")
C.ok(any(t == 1 and f == 60 and g > 0 for _, t, f, g, _ in bs) and any(t == 1 and f == 350 and g < 0 for _, t, f, g, _ in bs),
     "Kick: weight at 60 Hz, the box at 350 Hz taken out")
for k in range(LIBN):
    call(fx, "lib_load", k)
    b_, c_ = bands(fx), curve(fx)
    want = [max(-36, min(24, sum(ana(t, f, g, q, call(fx, "pt_freq", i)) for _, t, f, g, q in b_))) for i in (0, 300, 700, 1023)]
    C.ok(all(abs(c_[i] - w) < 1e-6 for i, w in zip((0, 300, 700, 1023), want)), f"{names[k]}: the drawing is the bands' shape")
    call(fx, "lib_load", k)
    C.ok(bands(fx) == b_ and curve(fx) == c_, f"{names[k]}: the same every time")

call(fx, "thumb_build", names.index("Low Cut"))
base = int(vm["THUMBS"]) + 64 * names.index("Low Cut")
th = [vm.mem[base + p] for p in range(64)]
C.ok(th[0] < -20 and abs(th[63]) < 0.01, "Low Cut's thumbnail: down at the start, 0 dB at the end")
set_curve(fx, [5.0] * N)
call(fx, "memcpy", int(vm["USER"]) + 2 * int(vm["USTRIDE"]), int(vm["CURVE"]), N)
call(fx, "thumb_build", LIBN + 2)
base = int(vm["THUMBS"]) + 64 * (LIBN + 2)
C.ok(all(vm.mem[base + p] == 5 for p in range(64)), "A kept EQ's thumbnail is made from its drawing")

C.done()

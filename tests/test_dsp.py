"""The sound: Natural (no delay, flat is exact, what plays is what the
canvas shows, glides without clicks), Linear (its delay against what
REAPER is told, flat is exact, the analog shape, every frequency's timing
kept, crossfades), Amount, Output, Bypass, left and right, the sample
rate, what a project keeps, the spectrum.

    python3 tests/test_dsp.py
"""

import math

import numpy as np

import check as C
from check import call, set_band, bands

SR = 48000.0


def fresh(sr=SR):
    fx = C.load(srate=sr)
    fx.block(64)
    return fx, fx.vm


def settle(fx):
    """Blocks until every glide is over (Natural) or the filter asked for is
    the one playing (Linear)."""
    vm = fx.vm
    if vm["slider3"] >= 0.5:
        for _ in range(200):
            fx.block(64)
            if not vm["design_req"] and not vm["xf_on"]:
                break
        fx.block(int(vm["PART"]))
    else:
        fx.block(64)
        fx.block(int(vm["RAMP"]) + 64)


def run(fx, left, right=None):
    right = right if right is not None else [0.0] * len(left)
    L, R = [], []
    pos = 0
    while pos < len(left):
        b = min(1024, len(left) - pos)
        l, r = fx.block(b, [left[pos:pos + b], right[pos:pos + b]])
        L += l
        R += r
        pos += b
    return np.array(L), np.array(R)


def impulse(fx, n=16384, right=False):
    x = [0.0] * n
    x[0] = 1.0
    z = [0.0] * n
    return run(fx, z, x) if right else run(fx, x, z)


def db_at(h, f, sr=SR):
    n = 1 << 17
    H = np.fft.rfft(h, n)
    k = f / (sr / n)
    i = int(k)
    m = abs(H[i]) * (1 - (k - i)) + abs(H[i + 1]) * (k - i)
    return 20 * math.log10(max(m, 1e-12))


def want(fx, f):
    return call(fx, "want_db", f)


def resp_at(fx, i):
    call(fx, "resp_update")
    return fx.vm.mem[int(fx.vm["RESP"]) + i]


def tone(f, n, a=0.5, sr=SR):
    return [a * math.sin(2 * math.pi * f * i / sr) for i in range(n)]


# --------------------------------------------------------------------------
# Natural: no delay, and flat is exact

fx, vm = fresh()
C.eq(vm["ext_noinit"], 1.0, "ext_noinit: @init doesn't run again at every play")
C.eq((vm["pdc_delay"], vm["pdc_bot_ch"], vm["pdc_top_ch"]), (0.0, 0.0, 2.0), "Natural: no delay, so REAPER is told of none")
rng = np.random.default_rng(1)
noise = list(rng.normal(0, 0.3, 4096))
noise2 = list(rng.normal(0, 0.3, 4096))
L, R = run(fx, noise, noise2)
C.ok(list(L) == noise and list(R) == noise2, "No bands: what comes out is exactly what went in, left and right")
set_band(fx, 0, 1, 1000, 0, 1)
settle(fx)
L, R = run(fx, noise, noise2)
C.ok(list(L) == noise and int(vm["act_n"]) == 0, "A band at 0 dB is not played at all: still exact")

# what plays is what the canvas shows
fx, vm = fresh()
set_band(fx, 0, 5, 40, 0, 0.707)
set_band(fx, 1, 1, 300, -4, 1.2)
set_band(fx, 2, 1, 3000, 5, 2)
set_band(fx, 3, 3, 10000, 3, 0.707)
settle(fx)
L, R = impulse(fx, 32768)
worst = 0
for i in range(40, 1024, 41):
    f = call(fx, "pt_freq", i)
    worst = max(worst, abs(db_at(L, f) - resp_at(fx, i)))
C.ok(worst < 0.02, f"Natural: what is heard is what the canvas shows, 40 Hz to 20 kHz ({worst:.3f} dB at most)")
worst = max(abs(db_at(L, f) - want(fx, f)) for f in (50, 100, 300, 1000, 3000, 6000, 10000, 15000, 20000))
C.ok(worst < 0.6, f"and within {worst:.2f} dB of the analog shape all the way to 20 kHz")
Lr, Rr = impulse(fx, 32768, right=True)
C.ok(np.max(np.abs(L - Rr)) < 1e-12 and np.max(np.abs(R)) < 1e-15 and np.max(np.abs(Lr)) < 1e-15,
     "Left and right get the same filters, and nothing crosses between them")
C.ok(abs(L[0]) > 0.3, "Natural is not delayed: the click comes straight out")

# a bell high up, where most digital EQs squash it
fx, vm = fresh()
set_band(fx, 0, 1, 15000, 9, 1)
settle(fx)
L, _ = impulse(fx)
C.ok(abs(db_at(L, 15000) - 9) < 0.1 and abs(db_at(L, 20000) - want(fx, 20000)) < 0.8,
     f"A 9 dB bell at 15 kHz: 9 dB there ({db_at(L, 15000):.2f}), and its analog shape at 20 kHz ({db_at(L, 20000):.2f} against {want(fx, 20000):.2f})")
fx44, vm44 = fresh(44100.0)
set_band(fx44, 0, 1, 15000, 9, 1)
settle(fx44)
L, _ = impulse(fx44)
C.ok(abs(db_at(L, 15000, 44100.0) - 9) < 0.2, f"at 44.1 kHz too ({db_at(L, 15000, 44100.0):.2f} dB at 15 kHz)")

# cuts
fx, vm = fresh()
set_band(fx, 0, 6, 100, 0, 0.707)
settle(fx)
L, _ = impulse(fx, 32768)
C.near(db_at(L, 100), -3, 0.05, "A 48 dB low cut: 3 dB down at its frequency")
C.near(db_at(L, 50), want(fx, 50), 0.1, f"{want(fx, 50):.1f} dB an octave under it, as the analog filter")
C.near(db_at(L, 1000), 0, 0.01, "untouched above")

# --------------------------------------------------------------------------
# Glides: a change never clicks

fx, vm = fresh()
x = tone(1000, 4800)
run(fx, x[:960])
set_band(fx, 0, 1, 1000, 12, 1)
L, _ = run(fx, x[960:])
env = [max(abs(v) for v in L[i:i + 48]) for i in range(0, 960, 48)]
C.ok(env[0] < 0.7 and env[-1] > 1.9, f"A band switched on glides in over 10 ms: from {env[0]:.2f} to {env[-1]:.2f}")
steps = np.max(np.abs(np.diff(L)))
C.ok(steps < 2 * math.pi * 1000 / SR * 0.5 * 4.2, f"with no step bigger than the louder tone's own ({steps:.3f})")
set_band(fx, 0, 0, 1000, 12, 1)
L, _ = run(fx, x[:960])
C.ok(abs(L[0]) > 0.5 * abs(x[0]) and np.max(np.abs(np.diff(L))) < 0.27, "switched off, it glides out")
L, _ = run(fx, x[:960])
C.ok(list(L) == x[:960] and int(vm["act_n"]) == 0, "and then the sound is exact again, nothing playing")

fx, vm = fresh()
set_band(fx, 0, 1, 500, 6, 1)
settle(fx)
run(fx, x[:960])
set_band(fx, 0, 2, 2000, -12, 0.707)
L, _ = run(fx, x)
C.ok(np.max(np.abs(np.diff(L))) < 0.27, "A band changed from a bell to a shelf glides too")

# automation: a band swept every block stays smooth
fx, vm = fresh()
set_band(fx, 0, 1, 200, 9, 2)
settle(fx)
out = []
for k in range(40):
    set_band(fx, 0, 1, 200 * 2 ** (k / 8), 9, 2)
    l, _ = fx.block(64, [x[k * 64:(k + 1) * 64], x[k * 64:(k + 1) * 64]])
    out += l
C.ok(np.max(np.abs(np.diff(out))) < 0.4 and np.all(np.isfinite(out)), "A bell swept by automation, five octaves in 50 ms, stays smooth")

# --------------------------------------------------------------------------
# Amount, Output, Bypass

fx, vm = fresh()
set_band(fx, 0, 1, 1000, 12, 1)
set_band(fx, 1, 6, 100, 0, 0.707)
fx.set_slider(1, 50)
settle(fx)
L, _ = impulse(fx, 32768)
C.near(db_at(L, 1000), 6, 0.05, "Amount 50%: the bell half as tall")
C.near(db_at(L, 100), -3, 0.1, "the low cut as it was")
fx.set_slider(1, 100)
settle(fx)
L0, _ = impulse(fx, 32768)
fx.set_slider(2, 6)
settle(fx)
L, _ = impulse(fx, 32768)
C.near(db_at(L, 5000) - db_at(L0, 5000), 6, 0.01, "Output +6 dB: everything 6 dB louder")
fx.set_slider(4, 1)
settle(fx)
L, R = run(fx, noise, noise2)
C.ok(list(L) == noise and list(R) == noise2, "Bypass: the plain sound, exactly")
fx.set_slider(4, 0)
L, _ = run(fx, x[:960])
Ls, _ = run(fx, x[:960])
C.ok(np.max(np.abs(np.diff(L))) <= np.max(np.abs(np.diff(Ls))) * 1.02, "and back, gliding: no step bigger than the EQ'd tone's own")

# --------------------------------------------------------------------------
# Linear: the analog shape, every frequency's timing kept

fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
settle(fx)
C.eq(vm["pdc_delay"], 1024.0 + 8192, "Linear at 24 kHz: REAPER is told of 9216 samples' delay")
L, R = impulse(fx, 12288)
d = np.zeros(len(L))
d[9216] = 1
C.ok(np.max(np.abs(L - d)) < 1e-12, "Flat in Linear: exactly what went in, 9216 samples later")
set_band(fx, 0, 1, 1000, 6, 1)
set_band(fx, 1, 5, 80, 0, 0.707)
set_band(fx, 2, 3, 6000, -4, 0.707)
settle(fx)
L, R = impulse(fx, 20480)
worst = max(abs(db_at(L, f, 24000.0) - want(fx, f)) for f in (100, 200, 500, 1000, 2000, 5000, 8000, 11000))
C.ok(worst < 0.1, f"Linear: the analog shape exactly, 100 Hz to 11 kHz ({worst:.3f} dB at most)")
C.near(db_at(L, 80, 24000.0), -3, 0.5, "and the low cut 3 dB down at 80 Hz")
c = 9216
C.ok(max(abs(L[c + i] - L[c - i]) for i in range(1, 8192)) < 1e-9, "The filter is symmetric about its middle: every frequency keeps its timing")
k = int(call(fx, "freq_pt", 1000) + 0.5)
call(fx, "resp_update")
C.near(vm.mem[int(vm["RESP"]) + k], db_at(L, call(fx, "pt_freq", k), 24000.0), 0.05, "What the canvas shows in Linear is what is heard")
Lr, Rr = impulse(fx, 20480, right=True)
# (alike to rounding: the two travel as one complex signal through 16384-point sums)
C.ok(np.max(np.abs(L - Rr)) < 1e-8 and np.max(np.abs(R)) < 1e-12, f"Left and right alike, and apart ({np.max(np.abs(L - Rr)):.2g}, {np.max(np.abs(R)):.2g})")

fx.set_slider(2, -6)
settle(fx)
L2, _ = impulse(fx, 20480)
C.near(db_at(L2, 1000, 24000.0) - db_at(L, 1000, 24000.0), -6, 0.01, "Output in Linear: −6 dB")

# a steep cut's far side stays deep: the window does that
fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
set_band(fx, 0, 6, 500, 0, 0.707)
settle(fx)
L, _ = impulse(fx, 20480)
C.ok(all(db_at(L, f, 24000.0) < -60 for f in (60, 100, 150, 200)),
     f"Linear, a 48 dB cut at 500 Hz: more than 60 dB down from 200 Hz under it ({max(db_at(L, f, 24000.0) for f in (60, 100, 150, 200)):.1f})")

# low, narrow bands keep their shape: the filter is long, its window gentle
fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
set_band(fx, 0, 1, 40, -20, 8)
set_band(fx, 1, 6, 25, 0, 0.707)
settle(fx)
L, _ = impulse(fx, 20480)
C.near(db_at(L, 40, 24000.0), want(fx, 40), 1.0, f"Linear, a −20 dB notch of Q 8 at 40 Hz: {db_at(L, 40, 24000.0):.1f} dB there")
C.near(db_at(L, 20, 24000.0), want(fx, 20), 1.0, f"and a 48 dB cut at 25 Hz: {db_at(L, 20, 24000.0):.1f} dB at 20 Hz against {want(fx, 20):.1f}")

# a band that rings longer than the filter: the taper keeps the rest clean
fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
set_band(fx, 0, 1, 20, 12, 18)
settle(fx)
L, _ = impulse(fx, 20480)
far = max(abs(db_at(L, f, 24000.0) - want(fx, f)) for f in (300, 700, 1500, 3000, 7000))
C.ok(far < 0.008, f"Linear, a Q 18 bell at 20 Hz: the rest of the range untouched ({far:.4f} dB at most)")

fx48, vm48 = fresh()
fx48.set_slider(3, 1)
set_band(fx48, 0, 1, 15000, 9, 1)
settle(fx48)
C.eq(vm48["pdc_delay"], 2048.0 + 16384, "Linear at 48 kHz: 18432 samples (384 ms), a filter 0.7 s long")
L, _ = impulse(fx48, 36864)
C.near(db_at(L, 15000), 9, 0.1, "A 9 dB bell at 15 kHz, exactly, in Linear")
C.near(db_at(L, 20000), want(fx48, 20000), 0.1, "and its analog shape at 20 kHz")

# a change crossfades in
fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
settle(fx)
y = tone(1000, 32000, sr=24000.0)
run(fx, y[:12000])      # the tone itself arrives 9216 samples late
set_band(fx, 0, 1, 1000, -30, 4)
L, _ = run(fx, y[12000:])
# a click is a sudden change of slope: a sine's second difference is at
# most its amplitude times w^2; a jump from one filter to the other breaks it
w = 2 * math.pi * 1000 / 24000
C.ok(np.max(np.abs(np.diff(L, 2))) < 0.5 * w * w * 1.2,
     f"Linear: a change crossfades in, no click ({np.max(np.abs(np.diff(L, 2))):.4f} against {0.5 * w * w:.4f})")
C.ok(np.max(np.abs(L[-1000:])) < 0.03, "and the new filter plays")

# designs only when asked, at most every other piece
fx, vm = fresh(24000.0)
fx.set_slider(3, 1)
settle(fx)
n0 = vm["designs"]
fx.block(2048)
C.eq(vm["designs"], n0, "Linear: no new filter while nothing changes")
for _ in range(20):
    set_band(fx, 0, 1, 1000, 3, 1)
    fx.block(64)
C.ok(vm["designs"] - n0 <= 20 * 64 / (2 * vm["PART"]) + 1, "and changes every block make one every other piece at most")

# switching
fx, vm = fresh()
set_band(fx, 0, 1, 1000, 6, 1)
settle(fx)
fx.set_slider(3, 1)
settle(fx)
C.ok(vm["pdc_delay"] == 18432 and vm["lin_on"] == 1, "Natural to Linear: the long filter plays, and REAPER is told")
fx.set_slider(3, 0)
settle(fx)
L, _ = impulse(fx)
C.ok(vm["pdc_delay"] == 0 and abs(db_at(L, 1000) - 6) < 0.05, "and back: no delay, the bands as before")

# --------------------------------------------------------------------------
# The sample rate, and what a project keeps

fx, vm = fresh()
set_band(fx, 0, 1, 2000, 6, 1.5)
vm["srate"] = 44100.0
fx.run("init")
settle(fx)
L, _ = impulse(fx)
C.near(db_at(L, 2000, 44100.0), 6, 0.05, "The sample rate changes: the filters are made again for it")
C.eq(bands(fx)[0][1:], (1, 2000.0, 6.0, 1.5), "the bands kept")

# and with no @init, which REAPER doesn't promise
for lin, word in ((0, "Natural"), (1, "Linear")):
    fx, vm = fresh()
    fx.set_slider(3, lin)
    set_band(fx, 0, 1, 1000, 12, 6)
    settle(fx)
    vm["srate"] = 96000.0
    vm["resp_req"] = 0
    fx.block(64)
    C.eq(vm["resp_req"], 1.0, f"{word}, a new rate with no @init: the line on the canvas is made again")
    settle(fx)
    L, _ = impulse(fx, 40960) if lin else impulse(fx)
    C.near(db_at(L, 1000, 96000.0), 12, 0.05, f"{word}: the 1 kHz bell stays at 1 kHz")
    C.near(db_at(L, 2000, 96000.0), 0, 0.5, "and isn't at 2 kHz")
    C.eq(bands(fx)[0][1:], (1, 1000.0, 12.0, 6.0), "the band kept")

fx, vm = fresh()
call(fx, "lib_load", 10)
vm["ui_text"], vm["tool"], vm["fit_max"] = 1.5, 10, 5
saved = fx.save()
fx2, vm2 = fresh()
fx2.load(saved)
C.ok(C.curve(fx2) == [float(np.float32(v)) for v in C.curve(fx)], "A project keeps the drawing")
C.eq((vm2["ui_text"], vm2["tool"], vm2["fit_max"]), (1.5, 10.0, 5.0), "the text size, the tool and how many bands")
fx3, vm3 = fresh()
fx3.load([1, 0] + [float("nan")] * 1100)
C.ok(vm3["ui_text"] == 1 and 1 <= vm3["fit_max"] <= 12, "Nonsense is put back to sense")

# --------------------------------------------------------------------------
# The spectrum

fx, vm = fresh()
fx.block(8192, [tone(440, 8192), tone(440, 8192)])
call(fx, "ana_update")
C.eq(vm["spec_live"], 1.0, "Sound in: the spectrum is measured")
spec = [vm.mem[int(vm["SPEC"]) + i] for i in range(1024)]
k = int(call(fx, "freq_pt", 440) + 0.5)
C.ok(spec.index(max(spec)) in range(k - 3, k + 4), "a tone at 440 Hz shows as the peak there")

C.done()

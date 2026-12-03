"""Screenshots of the window, drawn by the test mock (Liberation Sans for
Arial), for the README and for looking at a change.

    python3 tools/shot.py docs/images
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))
import numpy as np  # noqa: E402
import check as C  # noqa: E402
from check import call, set_curve  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)
SR = 48000.0


def music(fx, n=16384):
    """Something to see in the spectrum: a bass note, a chord and a hiss."""
    rng = np.random.default_rng(3)
    t = np.arange(n) / SR
    x = 0.25 * np.sin(2 * np.pi * 55 * t)
    for f in (220, 277.2, 329.6, 440):
        for h in range(1, 12):
            x += 0.05 / h * np.sin(2 * np.pi * f * h * t)
    noise = np.cumsum(rng.normal(0, 1, n))
    noise = np.diff(noise, prepend=0) * 0.02 + 0.002 * noise / max(1, np.max(np.abs(noise)))
    x = list(x + noise)
    fx.block(n, [x, x])


def bell(f, fc, g, w):
    return g * math.exp(-(math.log2(f / fc) / w) ** 2)


def shot(name, setup, w=1100, h=680, scale=2):
    fx = C.load(srate=SR, host={"files": {}, "track": 0})
    g = fx.gfx
    g.w, g.h = w * scale, h * scale
    fx.vm["ui_text"] = scale
    g.frame(mouse=(0, 0), cap=0)
    setup(fx, fx.vm, g)
    g.save(os.path.join(out, name))
    print(os.path.join(out, name))


def drawn(fx, vm, g, shape):
    g.click("Dismiss")
    g.frame()
    set_curve(fx, shape)
    call(fx, "fit_run", 1, 12)
    vm["curve_dirty"] = 0
    music(fx)
    g.frame()
    g.frame()


def smile(fx, vm, g):
    # a hand-drawn smile, a little wobbly, and a low cut drawn to the floor
    drawn(fx, vm, g, lambda f: -36 if f < 32 else
          5.5 / (1 + (f / 110) ** 2) + 5 * (f / 7000) ** 2 / (1 + (f / 7000) ** 2)
          + bell(f, 650, -3.5, 1.1) + 0.6 * math.sin(math.log2(f) * 5))
    g.frame(mouse=(0, 0), cap=0)


def chosen(fx, vm, g):
    g.click("Dismiss")
    g.frame()
    call(fx, "lib_load", 10)
    vm["lib_last"] = 10
    music(fx)
    g.click("Bands")
    b = [x for x in C.bands(fx) if x[1] == 1][1][0]
    vm["sel_band"] = b
    g.frame()
    g.frame(mouse=(call(fx, "dot_x", b), call(fx, "dot_y", b)), cap=0)


def telephone(fx, vm, g):
    drawn(fx, vm, g, lambda f: -36 if f < 300 or f > 3500 else bell(f, 1500, 6, 0.5))
    g.frame(mouse=(0, 0), cap=0)


shot("eq-drawer-bands.png", smile)
shot("eq-drawer.png", chosen)
shot("eq-drawer-draw.png", telephone)

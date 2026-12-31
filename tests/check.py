"""The few lines every suite shares: counting checks and failures, and
saying how it went. Imported by each test, so each still runs on its own:

    python3 tests/test_bands.py

EQ_DRAWER_SAY=1 prints passing checks too, with their numbers.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JSFX_PATH = os.path.join(ROOT, "effects", "EQ Drawer.jsfx")
sys.path.insert(0, HERE)

SAY = os.environ.get("EQ_DRAWER_SAY")
failures = 0
checks = 0


def ok(cond, what):
    global failures, checks
    checks += 1
    if not cond:
        failures += 1
        print("FAIL  " + what)
    elif SAY:
        print("ok    " + what)
    return bool(cond)


def eq(got, want, what):
    global failures, checks
    checks += 1
    if got != want:
        failures += 1
        print(f"FAIL  {what}\n        got  {got!r}\n        want {want!r}")
        return False
    if SAY:
        print(f"ok    {what}: {got!r}")
    return True


def near(got, want, tol, what):
    global failures, checks
    checks += 1
    if not abs(got - want) <= tol:  # so a NaN fails
        failures += 1
        print(f"FAIL  {what}\n        got  {got!r}\n        want {want!r} (within {tol})")
        return False
    if SAY:
        print(f"ok    {what}: {got!r}")
    return True


def done():
    if failures:
        print(f"{failures} of {checks} checks failed")
        sys.exit(1)
    print(f"{checks} checks passed")


def load(**kw):
    from eel import JSFX
    fx = JSFX(JSFX_PATH, **kw)
    fx.init()
    return fx


N = 1024


def curve(fx):
    vm = fx.vm
    a = int(vm["CURVE"])
    return list(vm.mem[a:a + N])


def set_curve(fx, values):
    """The drawing, from N values or a function of the frequency in Hz."""
    vm = fx.vm
    a = int(vm["CURVE"])
    if callable(values):
        values = [values(20 * 1000 ** (i / (N - 1))) for i in range(N)]
    for i, v in enumerate(values):
        vm.mem[a + i] = v
    vm["curve_dirty"] = 1


def bands(fx):
    """The bands that are on: (number, type, Hz, dB, Q)."""
    vm = fx.vm
    out = []
    for b in range(12):
        n = 11 + 4 * b
        t = int(round(vm[f"slider{n}"]))
        if t:
            out.append((b, t, vm[f"slider{n + 1}"], vm[f"slider{n + 2}"], vm[f"slider{n + 3}"]))
    return out


def set_band(fx, b, t, f=1000.0, g=0.0, q=0.707):
    """A band set as REAPER would (automation, or the plug-in's own sliders)."""
    n = 11 + 4 * b
    vm = fx.vm
    vm[f"slider{n}"], vm[f"slider{n + 1}"], vm[f"slider{n + 2}"], vm[f"slider{n + 3}"] = t, f, g, q
    fx.run("slider")


def call(fx, name, *args):
    """Calls one of the scripts' functions by name."""
    # numbers go in through variables: EEL2 reads no exponents (1e-06)
    parts = []
    for k, a in enumerate(args):
        if isinstance(a, str):
            parts.append(a)
        else:
            fx.vm[f"call_arg{k}"] = float(a)
            parts.append(f"call_arg{k}")
    src = f"{name}({', '.join(parts)})"
    f = fx.vm.run_src(src, "call")
    fx.section = "gfx"
    try:
        return f()
    finally:
        fx.section = None

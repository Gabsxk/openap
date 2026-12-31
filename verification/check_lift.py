"""Cross-check the public adapter against the Julia implementation."""
from itertools import product
from math import isclose, pi, radians
from pathlib import Path
from subprocess import check_output
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from openap import Drag
from openap.high_lift import setting, coefficients, configured_roll, ideal_curve, factor

lines = check_output([sys.argv[1] if len(sys.argv)>1 else "julia", "--startup-file=no",
                      "julia/check_lift.jl"], text=True).splitlines()
models = ("A319-112", "A320-214", "A320-216", "A321-211")
cases = product(models, ("1+F", "2", "3"), (0, 3, 6), (None, .1, .2, .5, 1.))
airframes = {m: Drag(m[:4]) for m in models}
for (model, conf, angle, ratio), line in zip(cases, lines, strict=True):
    drag = airframes[model]
    wing = drag.aircraft["wing"]
    span = wing["span"]
    flap = setting(model, conf)[1]
    k = 1/(1/drag.polar["clean"]["k"] + pi*span**2/wing["area"]*.0026*flap)
    curve = ideal_curve(model, conf, k, 0., radians(6))
    h = None if ratio is None else ratio * span
    cl, kh = coefficients(curve, radians(angle), k, h, span)
    state = configured_roll(drag, model, conf, curve, radians(angle), h,
        mass=100., density=1., speed=2., headwind=0., thrust=100., inclination=0., mu=.02)
    for a, b in zip((cl, kh, state.lift), map(float, line.split(",")), strict=True):
        assert isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
for h in (0, -1, float("nan"), .09*span):
    try:
        factor(h, span)
    except ValueError:
        continue
    raise AssertionError(h)
print(len(lines), "matched lift, induced factor and ground load cases")

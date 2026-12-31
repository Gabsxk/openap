"""Run from the repository root. Optional argument is the Julia executable."""
from itertools import product
from math import isclose
from pathlib import Path
from subprocess import check_output
import sys
from dataclasses import astuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "openap"))
from ground_roll import ground_roll

base = dict(mass=100., density=1., area=2., speed=0., headwind=0., thrust=100.,
            inclination=0., cl=1., cd0=.02, k=.04, mu=.02, gravity=10.)
assert ground_roll(**(base | dict(thrust=0))).acceleration == 0
assert ground_roll(**base).drag == 0
assert ground_roll(**base).acceleration == .8
for bad in (dict(mass=0), dict(headwind=-1), dict(cl=float("nan"))):
    try:
        ground_roll(**(base | bad))
    except ValueError:
        continue
    raise AssertionError(bad)

# Compare every output of both implementations for independent state combinations.
lines = check_output([sys.argv[1] if len(sys.argv)>1 else "julia", "--startup-file=no",
                      "julia/check.jl"], text=True).splitlines()
cases = product((0., 10., 20., 40.), (0., 5.), (0., .1))
for (v, w, angle), line in zip(cases, lines, strict=True):
    state = ground_roll(**(base | dict(speed=v, headwind=w, inclination=angle)))
    assert state.reaction >= 0 and (not state.released or state.rolling == 0)
    for a, b in zip(astuple(state), map(float, line.split(",")), strict=True):
        assert isclose(a, b, abs_tol=1e-12, rel_tol=1e-12), (state, line)
print("16 matched Python/Julia cases, seven outputs each")

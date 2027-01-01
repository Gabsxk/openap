"""Run from the project root. Only synthetic thrust data are used."""
from itertools import product
from math import isclose
from pathlib import Path
from subprocess import check_output
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from openap.aeroroll import installed_thrust, release_time, runway

axes = ([60.,80.,100.],[0.,.4],[250.,310.],[0.,3000.])
def fixture(n,m,t,h):
    return 500+n*(1-m)+t-h/100

grid = {idx: fixture(*(a[i] for a,i in zip(axes,idx)))
        for idx in product(*(range(len(a)) for a in axes))}
lines = check_output([sys.argv[1] if len(sys.argv)>1 else "julia","--startup-file=no",
                      "julia/check_aeroroll.jl"], text=True).splitlines()
cases = product((60.,70.,80.,95.,100.),(0.,.17,.4),(250.,295.,310.),(0.,500.,3000.))
for (n,m,t,h),line in zip(cases,lines,strict=True):
    result = installed_thrust(axes,grid,n1_pct=n,mach=m,static_k=t,pressure_alt_m=h)
    assert isclose(result,fixture(n,m,t,h),rel_tol=1e-12)
    assert isclose(result,float(line),rel_tol=1e-12)
assert release_time(1,2,3,-1)==1.75
state = runway(pitch=.1,mount=-.1,mass=100.,gravity=10.,density=1.,area=2.,
               speed=5.,headwind=5.,thrust=100.,cl=1.,cd0=.02,k=.04,mu=.02)
assert state.reaction==900 and state.rolling==18
try:
    installed_thrust(axes,grid,n1_pct=110,mach=0,static_k=290,pressure_alt_m=10)
except ValueError:
    pass
else:
    raise AssertionError("Extrapolation")
print(len(lines), "synthetic interpolation cases passed")

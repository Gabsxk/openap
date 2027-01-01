"""Compare steady cycle outputs across Python and Julia on synthetic inputs."""
import sys
from itertools import product
from math import isclose
from pathlib import Path
from subprocess import check_output

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "openap"))
from brayton import cycle, nozzle, mapped_cycle

base = dict(core_flow=60., bpr=5.7, opr=27.3, fan_pr=1.55, booster_pr=1.4,
            burner_k=1600., lhv=43e6, eta_f=.9, eta_b=.9, eta_c=.9,
            eta_hpt=.91, eta_lpt=.91, eta_shaft=.99, eta_burn=.99, inlet=.99,
            combustor=.95, core_duct=.99, bypass_duct=.99, lp_w=0., drag_area=.1)
lines = check_output([sys.argv[1] if len(sys.argv)>1 else "julia","--startup-file=no",
                      "julia/check_brayton.jl"], text=True).splitlines()
cases = product((0.,.15,.3),(270.,288.15,305.),(80000.,101325.),(0.,.02),(0.,.05),(0.,1e5))
for state, line in zip(cases, lines, strict=True):
    m,t,p,b,c,w = state
    params = dict(base,pressure_pa=p,bleed=b,cooling=c,hp_w=w)
    r = cycle(**params,mach=m,static_k=t)
    via_map = mapped_cycle(lambda *args: params,n1_pct=80.,mach=m,static_k=t,pressure_alt_m=0.)
    assert via_map == r
    values = [r[k] for k in ("net","propulsive","fuel","tsfc","efficiency","t3","t4","t45","t5","p5")]
    for jet in (r["core"],r["bypass"]):
        values.extend((jet.speed,jet.area))
    for a,b in zip(values,map(float,line.split(",")),strict=True):
        assert isclose(a,b,rel_tol=1e-11,abs_tol=1e-11), (state,a,b)
    assert r["net"] >= r["propulsive"] > 0
    if m == 0:
        assert r["efficiency"] == r["ram"] == r["external"] == 0
assert nozzle(3e5,400.,1e5,1.).choked
assert not nozzle(1.5e5,400.,1e5,1.).choked
for bad in (dict(eta_f=0),dict(cooling=1),dict(hp_w=1e9),dict(static_k=float("nan"))):
    try:
        cycle(**(dict(params,mach=m,static_k=t) | bad))
    except ValueError:
        continue
    raise AssertionError(bad)
print(len(lines),"states, 14 outputs each, Python and Julia agree")

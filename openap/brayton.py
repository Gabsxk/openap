"""AeroRoll: SI, single-engine, steady separate-flow cycle. See BRAYTON.md."""
from math import isfinite, sqrt
from typing import NamedTuple

GAMMA, R = 1.4, 287.3
N = (GAMMA - 1) / GAMMA
CP = R / N


class Jet(NamedTuple):
    speed: float
    pressure: float
    area: float
    gross: float
    choked: bool


def nozzle(pt, tt, ambient, flow):
    """Convergent nozzle with upstream losses already applied."""
    if not all(map(isfinite, (pt, tt, ambient, flow))) or min(tt, ambient, flow) <= 0 or pt <= ambient:
        raise ValueError("No positive expansion or invalid nozzle state")
    critical = pt * (2 / (GAMMA + 1)) ** (1 / N)
    pe = max(ambient, critical)
    te = tt * (pe / pt) ** N
    speed = sqrt(2 * CP * (tt - te))
    if speed <= 0:
        raise ValueError("Unresolved expansion")
    area = flow * R * te / (pe * speed)
    return Jet(speed, pe, area, flow * speed + (pe - ambient) * area, critical >= ambient)


def cycle(*, static_k, pressure_pa, mach, core_flow, bpr, opr, fan_pr, booster_pr,
          burner_k, lhv, eta_f, eta_b, eta_c, eta_hpt, eta_lpt, eta_shaft,
          eta_burn, inlet, combustor, core_duct, bypass_duct, bleed, cooling,
          hp_w, lp_w, drag_area):
    """All inputs explicit. Burner temperature precedes cooling-air mixing."""
    if not all(map(isfinite, locals().values())):
        raise ValueError("Nonfinite input")
    efficiencies = (eta_f, eta_b, eta_c, eta_hpt, eta_lpt, eta_shaft, eta_burn,
                    inlet, combustor, core_duct, bypass_duct)
    if not all(0 < x <= 1 for x in efficiencies):
        raise ValueError("Invalid efficiency or pressure recovery")
    if (min(static_k, pressure_pa, core_flow, bpr, lhv) <= 0
            or min(mach, hp_w, lp_w, drag_area, bleed, cooling) < 0
            or bleed + cooling >= 1 or min(fan_pr, booster_pr) < 1 or opr <= fan_pr*booster_pr):
        raise ValueError("Invalid operating point")

    # Adiabatic inlet, fan on both streams, booster on core only.
    v = mach * sqrt(GAMMA * R * static_k)
    t2 = static_k + v*v/(2*CP)
    p2 = inlet * pressure_pa * (t2/static_k)**(1/N)
    t13 = t2 * fan_pr**(N/eta_f)
    t25 = t13 * booster_pr**(N/eta_b)
    t3 = t25 * (opr/(fan_pr*booster_pr))**(N/eta_c)
    p4 = p2 * opr * combustor

    # Bleed leaves the system. Cooling air rejoins before the high turbine.
    if not t3 < burner_k < eta_burn*lhv/CP:
        raise ValueError("Infeasible burner balance")
    hot = 1 - bleed - cooling
    fuel_ratio = hot * CP * (burner_k-t3)/(eta_burn*lhv-CP*burner_k)
    gas = 1 - bleed + fuel_ratio
    t4 = ((hot+fuel_ratio)*burner_k + cooling*t3)/gas

    # Shaft loads are J per kg of core air, including accessory power.
    high = CP*(t3-t25) + hp_w/core_flow
    low = CP*((1+bpr)*(t13-t2) + t25-t13) + lp_w/core_flow
    t45 = t4 - high/(gas*CP*eta_shaft)
    t5 = t45 - low/(gas*CP*eta_shaft)
    if t5 <= 0:
        raise ValueError("Insufficient turbine work")
    p45 = p4 * (t45/t4)**(1/(N*eta_hpt))
    p5 = p45 * (t5/t45)**(1/(N*eta_lpt))

    # Keep external installation drag separate from internal losses.
    core = nozzle(p5*core_duct, t5, pressure_pa, gas*core_flow)
    bypass = nozzle(p2*fan_pr*bypass_duct, t13, pressure_pa, bpr*core_flow)
    ram = core_flow*(1+bpr)*v
    net = core.gross + bypass.gross - ram
    external = .5*GAMMA*pressure_pa*mach**2*drag_area
    propulsive = net - external
    if propulsive <= 0 or not isfinite(propulsive):
        raise ValueError("Outside positive thrust domain")
    fuel = core_flow*fuel_ratio
    return dict(t2=t2,t13=t13,t25=t25,t3=t3,t4=t4,t45=t45,t5=t5,
                p2=p2,p4=p4,p45=p45,p5=p5,core=core,bypass=bypass,ram=ram,
                net=net,external=external,propulsive=propulsive,fuel=fuel,
                tsfc=fuel/propulsive,efficiency=propulsive*v/(fuel*lhv))


def mapped_cycle(schedule, *, n1_pct, mach, static_k, pressure_alt_m):
    """Caller supplies a bounded map with actual pressure, mass flow and cycle inputs."""
    if not all(map(isfinite, (n1_pct,mach,static_k,pressure_alt_m))) or min(n1_pct,mach)<0 or static_k<=0:
        raise ValueError("Invalid map query")
    params = schedule(n1_pct, mach, static_k, pressure_alt_m)
    return cycle(static_k=static_k, mach=mach, **params)

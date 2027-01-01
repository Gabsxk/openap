module Brayton
export cycle, nozzle, mapped_cycle
const GAMMA=1.4
const R=287.3
const N=(GAMMA-1)/GAMMA
const CP=R/N

# Convergent nozzle. Determine the effective area required by continuity.
function nozzle(pt,tt,ambient,flow)
    all(isfinite,(pt,tt,ambient,flow)) && min(tt,ambient,flow)>0 && pt>ambient ||
        throw(DomainError(pt,"No positive expansion or invalid nozzle state"))
    critical=pt*(2/(GAMMA+1))^(1/N)
    pressure=max(ambient,critical)
    te=tt*(pressure/pt)^N
    speed=sqrt(2CP*(tt-te))
    speed>0 || throw(DomainError(speed))
    area=flow*R*te/(pressure*speed)
    gross=flow*speed+(pressure-ambient)*area
    (;speed,pressure,area,gross,choked=critical>=ambient)
end

"""Steady single-engine SI cycle with explicit internal and external losses."""
function cycle(;static_k,pressure_pa,mach,core_flow,bpr,opr,fan_pr,booster_pr,
               burner_k,lhv,eta_f,eta_b,eta_c,eta_hpt,eta_lpt,eta_shaft,eta_burn,
               inlet,combustor,core_duct,bypass_duct,bleed,cooling,hp_w,lp_w,drag_area)
    eff=(eta_f,eta_b,eta_c,eta_hpt,eta_lpt,eta_shaft,eta_burn,inlet,combustor,core_duct,bypass_duct)
    all(x->0<x<=1,eff) || throw(ArgumentError("Invalid efficiency or recovery"))
    inputs=(static_k,pressure_pa,mach,core_flow,bpr,opr,fan_pr,booster_pr,burner_k,
            lhv,bleed,cooling,hp_w,lp_w,drag_area)
    all(isfinite,inputs) && min(static_k,pressure_pa,core_flow,bpr,lhv)>0 &&
        min(mach,hp_w,lp_w,drag_area,bleed,cooling)>=0 && bleed+cooling<1 &&
        min(fan_pr,booster_pr)>=1 && opr>fan_pr*booster_pr ||
        throw(ArgumentError("Invalid operating point"))

    # Recover inlet totals. Split overall compression across three components.
    v=mach*sqrt(GAMMA*R*static_k)
    t2=static_k+v^2/(2CP)
    p2=inlet*pressure_pa*(t2/static_k)^(1/N)
    t13=t2*fan_pr^(N/eta_f)
    t25=t13*booster_pr^(N/eta_b)
    t3=t25*(opr/(fan_pr*booster_pr))^(N/eta_c)
    p4=p2*opr*combustor

    # Exclude customer bleed. Return cooling air before turbine entry.
    t3<burner_k<eta_burn*lhv/CP || throw(DomainError(burner_k))
    hot=1-bleed-cooling
    f=hot*CP*(burner_k-t3)/(eta_burn*lhv-CP*burner_k)
    gas=1-bleed+f
    t4=((hot+f)*burner_k+cooling*t3)/gas

    # Separate HP and LP shaft balances. Power inputs are in watts.
    high=CP*(t3-t25)+hp_w/core_flow
    low=CP*((1+bpr)*(t13-t2)+t25-t13)+lp_w/core_flow
    t45=t4-high/(gas*CP*eta_shaft)
    t5=t45-low/(gas*CP*eta_shaft)
    t5>0 || throw(DomainError(t5))
    p45=p4*(t45/t4)^(1/(N*eta_hpt))
    p5=p45*(t5/t45)^(1/(N*eta_lpt))

    # Retain pressure thrust when the nozzle chokes.
    core=nozzle(p5*core_duct,t5,pressure_pa,gas*core_flow)
    bypass=nozzle(p2*fan_pr*bypass_duct,t13,pressure_pa,bpr*core_flow)
    ram=core_flow*(1+bpr)*v
    net=core.gross+bypass.gross-ram
    external=.5*GAMMA*pressure_pa*mach^2*drag_area
    propulsive=net-external
    isfinite(propulsive) && propulsive>0 || throw(DomainError(propulsive))
    fuel=core_flow*f
    (;t2,t13,t25,t3,t4,t45,t5,p2,p4,p45,p5,core,bypass,ram,net,external,
      propulsive,fuel,tsfc=fuel/propulsive,efficiency=propulsive*v/(fuel*lhv))
end

# Require a caller-supplied operating schedule. No default N1 law is assumed.
function mapped_cycle(schedule;n1_pct,mach,static_k,pressure_alt_m)
    all(isfinite,(n1_pct,mach,static_k,pressure_alt_m)) && min(n1_pct,mach)>=0 &&
        static_k>0 || throw(ArgumentError("Invalid map query"))
    params=schedule(n1_pct,mach,static_k,pressure_alt_m)
    haskey(params,:mach) || haskey(params,:static_k) ? throw(ArgumentError("Duplicate state")) : nothing
    cycle(;static_k,mach,params...)
end
end

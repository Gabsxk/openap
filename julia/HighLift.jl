module HighLift
export setting, ideal_curve, factor, coefficients, configured_roll
include("GroundRoll.jl")

# EASA A.064 takeoff slat and flap angles in degrees.
function setting(model,conf)
    model in ("A319-112","A320-214","A320-216","A321-211") || throw(ArgumentError(model))
    large=model=="A321-211"
    Dict("1+F"=>(18,10),"2"=>(22,large ? 14 : 15),"3"=>(22,large ? 21 : 20))[conf]
end

# Cahill RM L8D09, p. 5. Treat the span fraction as an effective weight.
function ideal_curve(model,conf,k,lower,upper)
    flap=deg2rad(last(setting(model,conf)))
    all(isfinite,(k,lower,upper)) && k>0 && lower<upper || throw(DomainError(k))
    theta=acos(2*.176-1)
    shift=.780*(pi-theta+sin(theta))/pi*flap
    slope=inv(inv(2pi)+k)
    (;intercept=slope*shift,slope,lower,upper)
end

# Phillips and Hunsaker (2013), Eq. 5. Use nothing for free air.
function factor(height,span)
    isfinite(span) && span>0 || throw(DomainError(span))
    isnothing(height) && return 1.
    ratio=height/span
    isfinite(ratio) && ratio>=.1 || throw(DomainError(ratio))
    -expm1(-4.01*ratio^.717)
end

# Correct induced incidence at fixed geometric angle, then return the drag factor.
function coefficients(c,alpha,k,height,span)
    all(isfinite,(c.intercept,c.slope,c.lower,c.upper,alpha,k)) &&
        c.lower<c.upper && c.lower<=alpha<=c.upper && min(c.slope,k)>0 &&
        k*c.slope<1 || throw(DomainError(alpha))
    phi=factor(height,span)
    cl=(c.intercept+c.slope*alpha)/(1-c.slope*k*(1-phi))
    (;cl,k=phi*k)
end

# Supply the matching gear-down free-air polar and independent wing height.
function configured_roll(curve,alpha,k,height,span;state...)
    aero=coefficients(curve,alpha,k,height,span)
    GroundRoll.ground_roll(;state...,cl=aero.cl,k=aero.k)
end
end

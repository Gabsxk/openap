module AeroRoll
include("GroundRoll.jl")
export runway, release_time, installed_thrust

# Resolve the installed thrust line in the level runway frame, radians.
runway(;pitch,mount,state...)=GroundRoll.ground_roll(;inclination=pitch+mount,state...)

function release_time(t0,t1,load0,load1)
    all(isfinite,(t0,t1,load0,load1)) && t0<t1 && load0>0>=load1 ||
        throw(ArgumentError("Expected signed load bracket"))
    t0+(t1-t0)*load0/(load0-load1)
end

# One independently documented installation per grid. Julia arrays are one-based.
function installed_thrust(axes,values;n1_pct,mach,static_k,pressure_alt_m)
    query=(n1_pct,mach,static_k,pressure_alt_m)
    length(axes)==4 && n1_pct>=0 && mach>=0 && static_k>0 ||
        throw(ArgumentError("Invalid engine state"))
    bounds=map(axes,query) do axis,x
        length(axis)>=2 && all(isfinite,axis) && all(diff(axis).>0) &&
            first(axis)<=x<=last(axis) || throw(DomainError(x))
        i=min(searchsortedlast(axis,x),length(axis)-1)
        (i,(x-axis[i])/(axis[i+1]-axis[i]))
    end
    # Blend all sixteen cell corners without extrapolating.
    total=0.
    for bits in Iterators.product(ntuple(_->0:1,4)...)
        idx=ntuple(j->bounds[j][1]+bits[j],4)
        force=values[idx...]
        isfinite(force) && force>0 || throw(DomainError(force))
        total+=force*prod(bits[j]==1 ? bounds[j][2] : 1-bounds[j][2] for j in 1:4)
    end
    total
end
end

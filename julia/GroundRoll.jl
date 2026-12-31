module GroundRoll
export ground_roll

"""SI level-runway loads with externally supplied CL and thrust angle in radians."""
function ground_roll(;mass, density, area, speed, headwind, thrust, inclination,
                     cl, cd0, k, mu, gravity=9.80665)
    values=(mass,density,area,speed,headwind,thrust,inclination,cl,cd0,k,mu,gravity)
    all(isfinite,values) && min(mass,density,area,gravity)>0 || throw(DomainError(values))
    # Positive headwind increases flow relative to a rolling aircraft.
    airspeed=speed+headwind
    min(speed,airspeed,thrust,cd0,k,mu)>=0 || throw(DomainError(values))
    qs=density*airspeed^2*area/2
    lift=qs*cl
    drag=qs*(cd0+k*cl^2)
    # Impose unilateral contact and remove rolling resistance at release.
    support=mass*gravity-lift-thrust*sin(inclination)
    reaction=max(0.,support)
    rolling=mu*reaction
    drive=thrust*cos(inclination)-drag
    # The forward-only model holds at rest until thrust exceeds resistance.
    if speed==0
        drive=max(0.,drive)
        rolling=min(rolling,drive)
    end
    acceleration=(drive-rolling)/mass
    (;airspeed,lift,drag,reaction,rolling,acceleration,released=support<=0)
end
end

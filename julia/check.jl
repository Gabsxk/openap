include("GroundRoll.jl")
using .GroundRoll, Test
# Synthetic SI example with analytically checkable normal loads.
base=(mass=100.,density=1.,area=2.,speed=0.,headwind=0.,thrust=100.,
      inclination=0.,cl=1.,cd0=.02,k=.04,mu=.02,gravity=10.)
@test ground_roll(;base...,thrust=0.).acceleration==0
@test ground_roll(;base...).drag==0
@test ground_roll(;base...).acceleration≈.8
@test ground_roll(;base...,speed=40.).released
@test_throws DomainError ground_roll(;base...,headwind=-1.)
# Emit deterministic states for cross-language regression.
for speed in (0.,10.,20.,40.), headwind in (0.,5.), inclination in (0.,.1)
    r=ground_roll(;base...,speed,headwind,inclination)
    println(join((r.airspeed,r.lift,r.drag,r.reaction,r.rolling,r.acceleration,Int(r.released)),","))
end

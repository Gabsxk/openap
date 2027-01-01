include("Brayton.jl")
using .Brayton, Test
# Deliberately artificial verification fixture. No engine deck is implied.
base=(static_k=288.15,pressure_pa=101325.,mach=.2,core_flow=60.,bpr=5.7,opr=27.3,
    fan_pr=1.55,booster_pr=1.4,burner_k=1600.,lhv=43e6,eta_f=.9,eta_b=.9,
    eta_c=.9,eta_hpt=.91,eta_lpt=.91,eta_shaft=.99,eta_burn=.99,inlet=.99,
    combustor=.95,core_duct=.99,bypass_duct=.99,bleed=.02,cooling=.05,
    hp_w=100e3,lp_w=0.,drag_area=.1)
@test_throws DomainError nozzle(10.,400.,11.,1.)
@test_throws ArgumentError cycle(;base...,eta_c=0.)
@test_throws ArgumentError cycle(;base...,cooling=1.)
@test_throws ArgumentError cycle(;base...,mach=NaN)
@test_throws DomainError cycle(;base...,burner_k=400.)
@test_throws DomainError cycle(;base...,hp_w=1e9)
@test nozzle(3e5,400.,1e5,1.).choked
@test !nozzle(1.5e5,400.,1e5,1.).choked
params=Base.structdiff(base,(mach=0.,static_k=0.))
@test mapped_cycle((n,m,t,h)->params;n1_pct=80.,mach=.2,static_k=288.15,pressure_alt_m=0.).net≈cycle(;base...).net
# Ideal pressure ratio must collapse to the overall isentropic relation.
ideal=cycle(;base...,eta_f=1.,eta_b=1.,eta_c=1.,eta_hpt=1.,eta_lpt=1.,eta_shaft=1.,
    eta_burn=1.,inlet=1.,combustor=1.,core_duct=1.,bypass_duct=1.,bleed=0.,cooling=0.,hp_w=0.,drag_area=0.)
@test ideal.p5≈ideal.p2*base.opr*(ideal.t5/ideal.t4)^(1/Brayton.N)
@test ideal.t3≈ideal.t2*base.opr^Brayton.N
for mach in (0.,.15,.3), static_k in (270.,288.15,305.), pressure_pa in (80000.,101325.),
    bleed in (0.,.02), cooling in (0.,.05), hp_w in (0.,1e5)
    p=merge(base,(;mach,static_k,pressure_pa,bleed,cooling,hp_w))
    r=cycle(;p...)
    f=r.fuel/p.core_flow
    g=1-bleed+f
    cp=Brayton.CP
    @test cp*((1-bleed)*r.t3-g*r.t4)+f*p.lhv*p.eta_burn≈0 atol=1e-8
    @test g*cp*p.eta_shaft*(r.t4-r.t45)≈cp*(r.t3-r.t25)+hp_w/p.core_flow
    @test g*p.eta_shaft*(r.t45-r.t5)≈(1+p.bpr)*(r.t13-r.t2)+r.t25-r.t13
    @test r.net≈r.propulsive+r.external
    @test 0<=r.efficiency<1
    println(join((r.net,r.propulsive,r.fuel,r.tsfc,r.efficiency,r.t3,r.t4,r.t45,
        r.t5,r.p5,r.core.speed,r.core.area,r.bypass.speed,r.bypass.area),","))
end

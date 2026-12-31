include("HighLift.jl")
using .HighLift, Test
@test factor(nothing,35.8)==1
@test_throws DomainError factor(0.,35.8)
@test_throws DomainError factor(3.,35.8)
@test factor(4.,35.8)<factor(8.,35.8)<1
for model in ("A319-112","A320-214","A320-216","A321-211"), conf in ("1+F","2","3")
    large=model=="A321-211"
    area=large ? 128. : 124.
    flap=last(setting(model,conf))
    k=inv(inv(large ? .041 : .039)+pi*35.8^2/area*.0026*flap)
    curve=ideal_curve(model,conf,k,0.,deg2rad(6))
    @test_throws DomainError coefficients(curve,-1.,k,nothing,35.8)
    for angle in (0,3,6), ratio in (nothing,.1,.2,.5,1.)
        h=isnothing(ratio) ? nothing : 35.8*ratio
        c=coefficients(curve,deg2rad(angle),k,h,35.8)
        @test c.k<=k && c.cl>0
        r=configured_roll(curve,deg2rad(angle),k,h,35.8;mass=100.,density=1.,area,
            speed=2.,headwind=0.,thrust=100.,inclination=0.,cd0=.02,mu=.02)
        @test r.lift≈2area*c.cl
        println(join((c.cl,c.k,r.lift),","))
    end
end

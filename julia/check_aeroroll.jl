include("AeroRoll.jl")
using .AeroRoll, Test
# Synthetic multilinear surface. These coefficients are arbitrary software fixtures.
axes4=([60.,80.,100.],[0.,.4],[250.,310.],[0.,3000.])
fixture(n,m,t,h)=500+n*(1-m)+t-h/100
grid=[fixture(n,m,t,h) for n in axes4[1],m in axes4[2],t in axes4[3],h in axes4[4]]
query(n,m,t,h)=installed_thrust(axes4,grid;n1_pct=n,mach=m,static_k=t,pressure_alt_m=h)
@test_throws DomainError query(110.,0.,300.,0.)
@test release_time(1.,2.,3.,-1.)==1.75
@test_throws ArgumentError release_time(1.,2.,3.,1.)
for n in (60.,70.,80.,95.,100.),m in (0.,.17,.4),t in (250.,295.,310.),h in (0.,500.,3000.)
    result=query(n,m,t,h)
    @test result≈fixture(n,m,t,h)
    println(result)
end

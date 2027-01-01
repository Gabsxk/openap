# AeroRoll | separate-stream Brayton experiment

The Python module openap.brayton and Julia module julia/Brayton.jl expose cycle, nozzle and mapped_cycle. The existing installed_thrust interpolator remains a separate path for measured net-force grids. Do not feed a net force into a component pressure ratio or subtract installation losses from an already installed grid.

## Specify one steady operating point per engine

- static_k, pressure_pa, mach are actual inlet ambient conditions. core_flow is kg/s of air entering the core before bleed. bpr is bypass/core airflow. opr includes fan, booster and HP compressor. fan_pr and booster_pr are total pressure ratios.
- burner_k is hot-stream total temperature upstream of coolant return. lhv is J/kg. eta_f, eta_b, eta_c, eta_hpt, eta_lpt are polytropic efficiencies. eta_shaft multiplies delivered work on both shafts. eta_burn multiplies fuel heating value.
- inlet, combustor, core_duct and bypass_duct are retained total pressure fractions. bleed and cooling are disjoint fractions of core airflow. The former leaves with no credited axial force. The latter bypasses combustion and mixes at constant pressure before the HP turbine. hp_w and lp_w are extracted shaft power in watts.
- drag_area is incremental external drag area in square metres per engine. Set it to zero where airframe drag already includes these effects. The single-stream gas approximation uses constant gamma 1.4 and R 287.3 J/(kg K).

## Force accounting

The fan works on both streams. The low shaft also drives the booster. The high shaft drives the remaining compressor. Compute nozzle pressure thrust even when a converging jet chokes. Both reported areas are inferred from continuity, so this is a point calculation, not fixed-geometry map matching. Net is the sum of gross jet forces less captured inlet momentum. Propulsive subtracts the external debit from net. Fuel is kg/s. TSFC is kg/(N s) based on propulsive force. Efficiency is useful thrust power divided by chemical power, not thermal efficiency.

mapped_cycle requires a function accepting N1 percent, Mach, static K and pressure altitude in metres. It must reject unsupported states and return all cycle arguments except mach and static_k as a Python mapping or Julia named tuple. Provide traceable ambient pressure and operating parameters for the variant, bleed and control regime. N1 does not determine component operating lines on its own. There is no default fleet schedule.

## Reproduce

Run python verification/check_brayton.py from the repository root, optionally passing the Julia executable. The cases in julia/check_brayton.jl and verification/check_brayton.py are numerical fixtures, never CFM performance tables. The model omits transients, variable heat capacity, detailed cooling injection, surge margins, fixed-area matching and control limits. For research only.

## Sources

- Farokhi, Aircraft Propulsion, 2nd ed., chapters 3, 4 and 6. Component relations, thrust and nozzles.
- [NASA Glenn thrust equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/thrust-force/) and [nozzle design](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/nozzle-design/).
- [Ray, NASA TM 4591](https://ntrs.nasa.gov/api/citations/19940030735/downloads/19940030735.pdf). Force accounting terminology only.
- [EASA E.003](https://www.easa.europa.eu/en/downloads/7797/en). CFM56-5B architecture only.

# AeroRoll · experimental model

The name is provisional. The original [OpenAP at a19a1cd](https://github.com/junzis/openap/tree/a19a1cd559aa51c2ff385a71ee1884a53d866a33) is the frozen reference. This fork adds research modules while retaining the original import path and license. No aircraft or recorder data are bundled with these experiments beyond existing public model inputs.

## Interfaces

Use openap.aeroroll or include julia/AeroRoll.jl. The runway wrapper adds body pitch and installation angle in radians, then evaluates the [contact balance](GROUND_ROLL.md). For a steady longitudinal headwind H, airspeed is ground speed plus H. Start a tailwind segment only after ground speed reaches the tailwind magnitude. Compute signed support as mass times gravity minus lift minus the upward thrust component. Pass consecutive signed values, before clipping, to release_time. The estimate uses linear interpolation and assumes a continuous crossing. Stop at the first release. See [Leishman, Takeoff and Landing Performance](https://eaglepubs.erau.edu/introductiontoaerospaceflightvehicles/chapter/takeoff-landing-performance/).

installed_thrust performs four-dimensional multilinear interpolation returning newtons per engine. Supply four strictly increasing axes in this order, N1 percent, Mach number, static temperature in kelvin and pressure altitude in metres. Python uses a mapping indexed by four zero-based integers. Julia expects a one-based 4-D array. All sixteen corners of the queried cell must be finite and positive. Select a separate documented grid per variant, bleed condition and installation. Do not substitute rated static data, extrapolate or apply installation losses twice.

## Seven research priorities

1. Estimate configuration-specific incidence curves. [Current approximation](HIGH_LIFT.md) requires a matched angle reference.
2. Test proximity corrections against independent wing height and loads.
3. Populate the bounded installed-thrust interface with traceable data. No calibrated engine deck is included.
4. Use the [nonideal component model](BRAYTON.md) with measured efficiency maps when available. The current tests use synthetic losses, shaft loads and air splits.
5. Solve pitch moment and gear reactions with documented geometry, inertia and controls.
6. Identify parameters only in a designated development sample. Lock a separate DFDR validation sample before fitting.
7. Compare fuel and useful work per fuel energy on matched feasible departures. Report uncertainty and non-dominated alternatives.

Run python verification/check_aeroroll.py with Julia on PATH or pass its executable. Synthetic interpolation tests verify arithmetic only. Compare the frozen baseline and AeroRoll only where both are applicable. For other outputs report missing coverage. No operational use.

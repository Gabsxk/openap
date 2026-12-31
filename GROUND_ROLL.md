# Ground contact for OpenAP

Based on junzis/openap a19a1cd. The airborne Drag._cl closure estimates lift from weight and flight path angle. On a runway this would omit the normal reaction. Substitution into the induced term gives K L²/(qS), singular at rest before numerical clipping. A speed floor cannot restore wheel support.

The new scalar functions take independently supplied pre-stall lift coefficient and installed thrust. They evaluate L = qS CL, D = qS (CD0 + K CL²) and N = max(0, mg − L − T sin θ). Resolve thrust along the runway and subtract drag and μN. At rest the forward-only model holds until the available force exceeds resistance. Stop integration at release. See Anderson, Aircraft Performance and Design (1999), takeoff performance, and the upstream [polar model](https://github.com/junzis/openap/blob/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/drag.py).

## Interfaces

Use SI units and radians. Positive headwind increases airspeed relative to wheel speed. The Python adapter takes flap degrees, a wing-mounted engine and the fixed gear coefficient in the polar YAML. This differs from the MTOW correlation in Drag.nonclean. Neither gear estimate has been validated here. The generic Julia and Python kernels take the same explicit coefficients.

```python
from openap import Drag
from openap.ground_roll import from_openap

# Synthetic static test only. No aircraft performance inference.
state = from_openap(Drag("A320"), flap_deg=10, gear_down=True,
    mass=100., density=1., speed=0., headwind=0., inclination=0.,
    thrust=0., cl=0.4, mu=0.02)
assert state.acceleration == state.drag == 0
```

Run `python verification/check_ground.py` with Julia on PATH or pass its executable as the first argument. The test compares seven outputs across 16 synthetic states with absolute and relative tolerances of 1e-12. Run `julia julia/check.jl` for the standalone checks.

The model assumes a flat runway and constant longitudinal wind. It excludes reverse airflow, slopes, ground effect, braking, pitch dynamics and post-release flight. The adapter does not infer lift from flap angle. Neither parity nor dimensional checks establish accuracy against aircraft data.

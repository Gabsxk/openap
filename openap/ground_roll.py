"""SI point forces for steady wind on a level runway. Research use only."""
from dataclasses import dataclass
from math import isfinite, sin, cos


@dataclass(frozen=True)
class GroundState:
    airspeed: float
    lift: float
    drag: float
    reaction: float
    rolling: float
    acceleration: float
    released: bool


def ground_roll(*, mass, density, area, speed, headwind, thrust, inclination,
                cl, cd0, k, mu, gravity=9.80665):
    """Return instantaneous loads. Supply an independent pre-stall CL.

    Use kg, kg/m³, m², m/s, N and radians. Positive wind opposes travel.
    Thrust is the installed total. At release, stop the ground integrator.
    """
    inputs = (mass, density, area, speed, headwind, thrust, inclination,
              cl, cd0, k, mu, gravity)
    if not all(isfinite(x) for x in inputs) or min(mass, density, area, gravity) <= 0:
        raise ValueError("Invalid state or reference dimensions")
    airspeed = speed + headwind
    if min(speed, airspeed, thrust, cd0, k, mu) < 0:
        raise ValueError("Reverse flow or negative resistance input")

    # Wheel support removes the need to infer CL from weight at low speed.
    qs = 0.5 * density * airspeed**2 * area
    lift = qs * cl
    drag = qs * (cd0 + k * cl**2)
    support = mass * gravity - lift - thrust * sin(inclination)
    reaction = max(0.0, support)
    rolling = mu * reaction
    drive = thrust * cos(inclination) - drag
    # At rest resist only the applied load. Never roll backwards in this model.
    if speed == 0:
        rolling = min(rolling, max(0., drive))
        drive = max(0., drive)
    acceleration = (drive - rolling) / mass
    return GroundState(airspeed, lift, drag, reaction, rolling, acceleration, support <= 0)


def from_openap(drag, *, flap_deg, gear_down, lift_state=None, **state):
    """Use a Drag object's wing polar and fixed YAML gear increment."""
    wing, polar = drag.aircraft["wing"], drag.polar
    if drag.aircraft["engine"]["mount"] != "wing" or not 0 <= flap_deg <= 90:
        raise ValueError("Expected a wing-mounted engine and flap angle in degrees")
    from math import radians, pi
    flaps = polar["flaps"]
    delta = (flaps["lambda_f"] * flaps["cf/c"]**1.38 * flaps["Sf/S"]
             * sin(radians(flap_deg))**2)
    cd0 = polar["clean"]["cd0"] + delta + (polar["gears"] if gear_down else 0)
    aspect = wing["span"]**2 / wing["area"]
    k = 1 / (1 / polar["clean"]["k"] + pi * aspect * 0.0026 * flap_deg)
    if lift_state is not None:
        from .high_lift import coefficients
        if "cl" in state:
            raise ValueError("Use either explicit CL or a lift curve")
        curve, alpha, height = lift_state
        state["cl"], k = coefficients(curve, alpha, k, height, wing["span"])
    return ground_roll(area=wing["area"], cd0=cd0, k=k, **state)

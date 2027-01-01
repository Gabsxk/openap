"""AeroRoll experiments. No fleet performance tables are bundled."""
from bisect import bisect_right
from itertools import product
from math import isfinite
from .ground_roll import ground_roll


def runway(*, pitch, mount, **state):
    """Angles in radians, positive thrust offset above the aircraft datum."""
    return ground_roll(inclination=pitch + mount, **state)


def release_time(t0, t1, load0, load1):
    """Interpolate a bracketed crossing of the signed support demand in N."""
    if not all(map(isfinite, (t0, t1, load0, load1))) or not (t0 < t1 and load0 > 0 >= load1):
        raise ValueError("Expected a positive-to-nonpositive signed load bracket")
    return t0 + (t1 - t0) * load0 / (load0 - load1)


def installed_thrust(axes, values, *, n1_pct, mach, static_k, pressure_alt_m):
    """Interpolate a single engine installation in N using zero-based node tuples.

    Axes are N1 percent, Mach, static kelvin and pressure altitude in metres.
    Use a separate verified grid per variant, bleed and installation state.
    """
    query = (n1_pct, mach, static_k, pressure_alt_m)
    if len(axes) != 4 or n1_pct < 0 or mach < 0 or static_k <= 0:
        raise ValueError("Invalid engine state")
    indices, fractions = [], []
    for axis, x in zip(axes, query):
        if (len(axis) < 2 or not all(map(isfinite, axis)) or not isfinite(x)
                or any(a >= b for a, b in zip(axis, axis[1:]))
                or not axis[0] <= x <= axis[-1]):
            raise ValueError("Unordered axis or unsupported state")
        i = min(bisect_right(axis, x) - 1, len(axis) - 2)
        indices.append(i)
        fractions.append((x-axis[i]) / (axis[i+1]-axis[i]))
    # Require every vertex even at a boundary. Never impute missing thrust.
    total = 0.
    for bits in product((0, 1), repeat=4):
        node = tuple(i + b for i, b in zip(indices, bits))
        force = values[node]
        if not isfinite(force) or force <= 0:
            raise ValueError("Invalid installed thrust")
        for bit, w in zip(bits, fractions):
            force *= w if bit else 1-w
        total += force
    return total

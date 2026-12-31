"""Pre-stall research model. Angles in radians unless explicitly marked."""
from math import acos, expm1, isfinite, pi, radians, sin
from typing import NamedTuple
from .ground_roll import from_openap


class Curve(NamedTuple):
    intercept: float
    slope: float
    lower: float
    upper: float


def setting(model, conf):
    """Return slat and flap degrees for the selected EASA A.064 subset."""
    if model not in ("A319-112", "A320-214", "A320-216", "A321-211"):
        raise ValueError("Aircraft outside the study")
    large = model == "A321-211"
    return {"1+F": (18, 10), "2": (22, 14 if large else 15),
            "3": (22, 21 if large else 20)}[conf]


def ideal_curve(model, conf, k, lower, upper):
    """Equivalent plain flap, referenced to clean zero lift. No slat increment."""
    flap = radians(setting(model, conf)[1])
    if not all(map(isfinite, (k, lower, upper))) or k <= 0 or lower >= upper:
        raise ValueError("Invalid free-air polar or incidence interval")
    # Cahill RM L8D09, p. 5. Scale by the OpenAP span fraction as a proxy.
    theta = acos(2 * .176 - 1)
    shift = .780 * (pi - theta + sin(theta)) / pi * flap
    slope = 1 / (1 / (2 * pi) + k)
    return Curve(slope * shift, slope, lower, upper)


def factor(height, span):
    """Wing height above the runway in m. None explicitly selects free air."""
    if not isfinite(span) or span <= 0:
        raise ValueError("Invalid span")
    if height is None:
        return 1.
    ratio = height / span
    if not isfinite(ratio) or ratio < .1:
        raise ValueError("Outside research domain h/b >= 0.10")
    # Phillips and Hunsaker (2013), Eq. 5, at fixed CL.
    return -expm1(-4.01 * ratio**.717)


def coefficients(curve, alpha, k, height, span):
    """Return CL and effective induced factor for an out-of-ground-effect curve."""
    if (not all(map(isfinite, (*curve, alpha, k))) or not curve.lower < curve.upper
            or not curve.lower <= alpha <= curve.upper or min(curve.slope, k) <= 0
            or k * curve.slope >= 1):
        raise ValueError("Invalid curve, angle or induced slope")
    phi = factor(height, span)
    # Remove only the reduction in induced incidence. Keep profile drag fixed.
    return ((curve.intercept + curve.slope * alpha) /
            (1 - curve.slope * k * (1 - phi)), phi * k)


def configured_roll(drag, model, conf, curve, alpha, height, **state):
    """Use a free-air Curve for the selected gear-down stratum."""
    if drag.ac.upper() != model[:4]:
        raise ValueError("OpenAP airframe mismatch")
    flap = setting(model, conf)[1]
    return from_openap(drag, flap_deg=flap, gear_down=True,
                       lift_state=(curve, alpha, height), **state)

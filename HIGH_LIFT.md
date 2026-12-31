# High lift and runway proximity

Use the Python module openap.high_lift or include julia/HighLift.jl. The ground_roll API remains compatible. Pass the out-of-ground-effect K from the matched configuration, never an already corrected value.

- setting returns paired slat and flap angles in degrees for A319-112, A320-214, A320-216 and A321-211. Source [EASA A.064 issue 61](https://www.easa.europa.eu/en/downloads/16507/en), extended flap limits.
- ideal_curve provides an equivalent plain flap sensitivity based on [Cahill, NACA RM L8D09, p. 5](https://ntrs.nasa.gov/api/citations/20050080791/downloads/20050080791.pdf). OpenAP data give flap chord ratio 0.176 and span ratio 0.780. The latter is a study weight, not an exact spanwise integration. No slat lift increment, slot flow, stall, twist, sweep or tail model is implied.
- Supply radians relative to clean zero lift for ideal curves. For an independently fitted free-air line supply Curve(intercept, slope_per_rad, lower_rad, upper_rad) in Python or a named tuple with those fields in Julia. Match airframe, configuration, gear and angle datum externally. Do not add the ideal flap shift to a fitted intercept.
- factor applies [Phillips and Hunsaker (2013), Eq. 5](https://doi.org/10.2514/1.C032152) at fixed lift. Take h as wing quarter-chord clearance in metres over a flat plane, with span b in metres. The study rejects h/b below 0.10 as a conservative modelling choice. None or nothing requests free air. Never substitute radio altitude directly or clamp an unsupported clearance.
- coefficients returns CL and corrected K. We approximate induced incidence by K CL in radians and rescale it by the drag ratio phi. Thus CL = CL_free / (1 - slope K (1 - phi)). This additional closure is an assumption. It is not the authors' lift correlation. At fixed lift only replace K by phi K. Leave CD0 unchanged.
- configured_roll forwards corrected coefficients to the wheel model. Python derives the polar from a Drag instance. Julia accepts matching polar inputs explicitly. Supply instantaneous wing height separately from body pitch and thrust inclination.

Run python verification/check_lift.py from the repository root with the upstream dependencies installed and Julia on PATH, or pass a Julia executable. The synthetic 0–6 degree interval is a numerical test window only. No flight calibration or operational limits are provided.

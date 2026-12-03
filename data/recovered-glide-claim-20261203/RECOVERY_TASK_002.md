# RECOVERY_GLIDE_002 — amendment of RECOVERY_GLIDE_001 after a control-law pilot failure

Declared 2026-11-21, before any production trajectory. RECOVERY_GLIDE_001 (`../recovery_glide_001/RECOVERY_TASK.md`, sha256 e066327c43318394ce3dc043582abe6cbdeff90a005083b7523057acd45eb213) applies unchanged except for the two items below. Its one smoke trajectory is kept in `../recovery_glide_001/smoke_out/` as a failed control law and is not used in any result.

## Why the amendment

The 001 smoke test was A006_TO250.F1/S03 at d = 0. Roll-out and pull-up behaved as declared: roll-out complete after 7.7 s, pull-up complete at 7,628 m with a peak load factor of 2.52. The archived `G0` glide law then commanded the maximum lift-to-drag lift coefficient (about 0.53) at Mach 0.86 with no load-factor bound. Over about 40 s the aircraft zoomed to 10,560 m and fell to 46 m/s calibrated airspeed (about 90 kt), on a near-ballistic arc with load factor 0.22 at the top. That is far below a 777's clean stalling speed. The trajectory then went through a lightly damped long-period climb-and-sink oscillation and was still airborne at the parent run's 00:45 horizon.

`G0` was written for gentle use from cruise-like states and was never used from a high-energy pull-up. The zoom is a property of that control law, not a credible manoeuvre. The failure concerns control-law behaviour only: no contact position was produced, and none was looked at.

## Change 1 — glide law with a load-factor band

In every glide and turn phase, the `G0` target lift coefficient CL* (archived bounded minimisation of CL/(CD+ΔCD)) is clipped to a load-factor band before the archived rate limit (±0.05/s, time constant 5 s) is applied:

CL_target = clip(CL*, 0.8·m·g/(q·S), min(1.3·m·g/(q·S), 0.95·CL_max))

The band [0.8, 1.3] g lets excess speed be traded for height in a gentle climb and lets the glide settle at its best lift-to-drag speed once that speed is reached. 1.3 g is the conventional buffet-margin load factor. Bank in the heading-fan turns (30°) needs 1.155 g for a level turn, which is inside the band.

## Change 2 — integration horizon

RECOVERY_TASK.md did not state a horizon, and the implementation inherited the parent run's 00:45:00 UTC (elapsed 18237 s). A modelled unpowered glide from 5–9 km lasts longer than that. The horizon is set to the end of the ERA5 time domain, 00:59:00 UTC (elapsed 19137 s). A trajectory still airborne then is recorded as `HORIZON_EXPIRED_AIRBORNE` with its last state; this outcome is added to the list.

## Unchanged

Start states, delays d ∈ {0, 5, 10, 15, 20} s, 10°/s roll-out, the n_lim 2.5 pull-up (and 2.0 in run C), the pull-up end at −4°, the structural criteria (Mach 0.96; CAS 1.0787 × V_MO,PS), PS-support and proxy handling, the arc-offset definition, runs A/B/C, the mesh checks and criteria, the 60,000 charged-second ceiling (the 9.5 s of the 001 smoke test counts against it), pilot-first order, stop conditions and wording rules.

## Known bias, stated in advance

The PS clean surrogate carries no windmilling-engine or RAT drag. In the 001 smoke trajectory the settled glide ratio over the ground was about 26, with tailwind. That is higher than the about-19 clean figure usually quoted for this class, so every glide range here should be read as an upper bound under this model.

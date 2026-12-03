# RECOVERY_GLIDE_001 — post-00:19:37 recovery and unpowered glide from the verified Mach 0.78 terminal states

Declared 2026-11-21 before any recovery or glide trajectory was computed. Nothing below may be changed after results are seen; any later change gets a new task identity.

## Question

The two final BFO observations fix the aircraft's vertical motion at 00:19:29 and 00:19:37 UTC and say nothing after 00:19:37. TERMINAL_TASK.md (packet 12f70a5) states that restarting after 00:19:37 to test post-message dynamics "would answer a different, fixed-response question" needing its own result and identity. This is that branch.

Starting from each verified 00:19:37 state, if control inputs began a recovery at a stated time after 00:19:37, could the aircraft be returned to a wings-level unpowered glide within declared structural limits, and where would that glide reach the sea surface? Where is that relative to the 7th arc?

This task does not ask whether anyone attempted a recovery. Pilot intent is not modelled. Results are conditional on the archived point-mass model, the PS clean-aircraft surrogate and the declared control schedule.

## Inputs (read-only)

- Parent run: `t39run/run2/W13_<flight>/` — the 13 Mach 0.78 parents of the completed terminal refit (evidence hashes as in `m078_terminal_refit_001/source_sha256.txt`).
- Start states: the 70 qualifying descents (held bank S01–S12, primary onset-only fit, finest-mesh max |z| ≤ 2, verified contact). For each, the 0.5 s refined record (`refined/<pre_ids[-1]>.json`): `result.final_state` at elapsed 16714.0 s (00:19:37), its `configuration`, and `result.proxy` (none is active at 00:19:37 for any of the 70).
- Parent clock `tf` and fuel-event lift coefficient `meta.CL` from that parent's `parent_variation.json`.
- Weather, geoid, surface and PS inputs exactly as in the parent run. Archived modules are imported unmodified. New logic lives only in `recovery.py` in this folder.

## Phases and control schedule

1. **Continued descent (0 ≤ t − 00:19:37 < d).** The archived configuration continues unchanged (same law, bank, lift ratio, drag increment, proxy behaviour) until recovery start. Recovery-start delays: **d ∈ {0, 5, 10, 15, 20} s**. Applied with d = 0, the recovery starts at 00:19:37 itself, so both BFO fits are preserved by construction for every d.
2. **Roll-out.** Bank goes linearly from its value at recovery start to 0 at **10°/s**. The lift coefficient is held at its value at recovery start (no unloading credited).
3. **Pull-up.** Wings level. The commanded lift coefficient is CL_cmd = min(n_lim·m·g/(q·S), 0.95·CL_max(M)), with **n_lim = 2.5** (primary). CL moves toward CL_cmd at a rate limited to the equivalent of **0.5 g per second** (dCL/dt ≤ 0.5·m·g/(q·S)). The phase ends when the air-relative flight-path angle reaches **−4°**.
4. **Glide.** The archived `G0` law: wings level and CL driven toward the maximum lift-to-drag value (archived rate limit ±0.05/s, time constant 5 s). Any excess speed is traded for height through the same law; no separate zoom manoeuvre is added.
5. **Optional turn (heading fan only).** This starts 20 s after the glide phase begins. Bank goes to 30° at 10°/s (right for positive offsets, left for negative), is held until the ground track has changed by the offset Δψ, then returns to 0 at 10°/s. The glide law continues throughout.

## Aerodynamics

- The PS clean surrogate is used wherever the state lies inside its support (Mach < mach_max and CL < CL_max).
- Outside that support, the archived parabolic polar proxy is fitted at entry, as in the parent run. **Departure from the archived treatment:** the proxy is dropped and the PS surrogate resumes when the state returns inside support with a 0.01 Mach margin. In the parent run the proxy was never left, because no trajectory came back inside.
- Windmilling-engine and RAT drag are not modelled; the configuration's archived drag increment (0, 0.005 or 0.015) is carried unchanged. This omission lengthens the glide; it is stated, not corrected.
- APU fuel burn continues as archived. APU fuel exhaustion is recorded as an event and does not change the aerodynamics.

## Structural and envelope criteria (recorded; the first one terminates)

- **Design dive Mach, terminating:** Mach ≥ **0.96**, which is MMO 0.89 from the PS B772 record plus the 0.07 margin of 14 CFR 25.335(b). Outcome `DESIGN_DIVE_LIMIT_EXCEEDED`; the trajectory is not credited as a recovery.
- **Design dive airspeed, terminating:** CAS ≥ **1.0787 × V_MO,PS**, where V_MO,PS is the PS-derived calibrated-airspeed crossover. The factor is the same proportional margin as 0.96/0.89. This is a declared stand-in: the certified V_D/M_D are not in the project's records. Same outcome code.
- Recorded only: first time Mach ≥ 0.89 (MMO), Mach ≥ 0.94 (minimum margin under 25.335(b), 0.05), and the first time outside PS support.
- Recorded: maximum load factor, minimum height during pull-up, height at pull-up completion.

## Outcomes per trajectory

`GLIDE_SURFACE_CONTACT` (recovered, then reached the surface in a glide); `DESIGN_DIVE_LIMIT_EXCEEDED`; `SURFACE_CONTACT_BEFORE_RECOVERY` (surface reached before the pull-up completed); `WEATHER_*` domain exits; `NUMERICAL_FAILURE`. All are retained, none are dropped.

For glide contacts: position, UTC, ground speed, descent rate, glide time; great-circle distance from that descent's 00:19:29 position; and the **arc offset**. The arc offset is the BTO the contact point would have at 00:19:29 minus the descent's own predicted BTO at 00:19:29, converted to kilometres with the local horizontal BTO gradient. Positive means farther from the satellite sub-point, i.e. outside the arc.

## Runs

- **A, straight ahead (primary):** 70 descents × 5 delays, no turn, n_lim 2.5. 350 trajectories.
- **B, heading fan:** for each flight, its S03 descent (S03 qualifies on all 13), d ∈ {0, 10}, Δψ ∈ {+45, −45, +90, −90, +135, −135, +180}. 182 trajectories. Together with run A's Δψ = 0 these give the reachable footprint.
- **C, g sensitivity:** S03 descents, all 5 delays, n_lim 2.0, straight ahead. 65 trajectories.
- **Mesh checks:** run A at max step 2 s for all; repeats at 1 s and 0.5 s for the 13 S03 descents at d = 0 and d = 10, plus, per flight, the run-A trajectory with the largest arc offset. Criteria: same outcome, contact positions within 500 m and times within 2 s for the finest pair. (The terminal-run criteria were 100 m and 1 s over about 40 s of flight; a glide covers about 20× longer.)

## Budget, order, stops

- Ceiling: **60,000 charged seconds**. Pilot first: A006_TO250.F1/S03, all 5 delays, run A. Record the cost, forecast the total, and continue only if the forecast is under the ceiling.
- Stop conditions: any start state failing to reproduce its archived 00:19:37 state (zero-recovery check: continuing the archived law from the start must reproduce the archived contact within the parent mesh tolerance); weather horizontal-domain exit on more than 10% of run A.
- Wording: report what is mechanically possible under the model; do not report whether a recovery happened. No search-coverage classification is made here; that needs dated, identified sonar layers and is a separate decision.

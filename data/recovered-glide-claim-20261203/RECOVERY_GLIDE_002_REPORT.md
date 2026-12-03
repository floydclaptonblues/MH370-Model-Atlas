# Recovery and unpowered glide after 00:19:37 — RECOVERY_GLIDE_002

Task identity: `RECOVERY_TASK.md` (sha256 e066327c…eb213), amended by `RECOVERY_TASK_002.md` (sha256 16aa3083…6158) after a control-law pilot failure, both declared before any production trajectory. The post-pilot sensitivity set is `EXPLORATORY_003X.md` (sha256 5fa98d59…df4a), labelled exploratory throughout. Starting states: the 70 qualifying descents of the Mach 0.78 terminal refit at their verified 0.5 s states at 00:19:37 UTC. Archived modules were imported unmodified.

**The question:** the two final BFO readings fix the vertical motion at 00:19:29 and 00:19:37 and say nothing after 00:19:37. Starting from each of those states, could control inputs return the aircraft to a wings-level unpowered glide within declared structural limits? If so, where would that glide reach the sea relative to the 7th arc? Pilot intent is not modelled. This task does not ask whether anyone attempted a recovery.

## Answer

**Possible, but only if the recovery began almost at once.** Starting the roll-out at 00:19:37, all 70 descents on all 13 flights recover within the limits. Starting 5 s later, only 9 of 70 do: configuration S05 on the nine short-gap flights. From 10, 15 or 20 s, none do. In the finer exploratory set, the S03 descents recover from 1 s and 2 s and fail from 3 s.

**What closes the window is airspeed, not height.** The descending aircraft gains 7.1–7.7 kt of calibrated airspeed per second over the first 10 s after 00:19:37. Rolling out of a 76–89° bank at 10°/s takes 8–9 s, and only then can the pull-up start. A recovery started 3–5 s after 00:19:37 passes the design-dive stand-in of 403 kt calibrated airspeed before the pull-up is complete.

With the limits recorded but not enforced (exploratory X3), height is never the constraint. A recovery started 20 s late still completes 2.9–3.1 km above the sea, but only after reaching 646–650 kt calibrated and Mach 1.13–1.14, far beyond any plausible airframe limit and beyond the aerodynamic model's validity. A faster 15°/s roll-out (X2) does not reopen the 5 s start.

**If the aircraft did recover, the glide reaches far beyond the reach of a steep descent.** The recovered trajectories have these properties:
- Pull-up completes 6.1–8.0 km above the sea, 13–19 s after 00:19:37, with peak load factor 2.4–2.5 g and peak Mach 0.80–0.89.
- Straight-ahead glides last 18–27 minutes and reach the sea between 00:38 and 00:47 UTC.
- The contact points lie 114–227 km from the aircraft's 00:19:29 position.
- At contact the aircraft is in a wings-level glide at 83–111 m/s ground speed, descending 5–7 m/s. That is very different from the high-speed impact of the uncontrolled descents.

## Where the glides end relative to the 7th arc

The arc offset is the distance from the surface 00:19:29 BTO ring of the same descent. Positive is outside the arc, away from the satellite.

| Population | Arc offset (km) | Distance from 00:19:29 position (km) |
|---|---|---|
| Uncontrolled descents (terminal refit, 70) | +6.1 to +13.2 | 2.7–7.8 |
| Glide after recovery, straight ahead, E− laws (35) | +185 to +229 | 181–227 |
| Glide after recovery, straight ahead, E+ laws (44) | −25 to +131 | 114–204 |
| Glide after recovery with a turn of 45–180°, S03 descents (91) | −187 to +221 | 182–251 |

Straight ahead, the glide heading is set by the direction the aircraft was turning when it rolled out:
- the E− (left-bank) laws come out heading about 139–143° true and glide south-east, away from the arc;
- the E+ (right-bank) laws come out heading about 189–241° and glide south to south-west, closer to the arc.

With a turn, the reachable footprint is a ring of radius about 180–250 km around the end of the pull-up, extending both inside and outside the arc (map: `recovery_glide_map.png`).

## Limits

- **The glide ranges are upper bounds.** The PS clean surrogate has no windmilling-engine or ram-air-turbine drag. The settled glide ratio over the ground is about 26 with tailwind, above the roughly 19 usually quoted for a clean aircraft of this class. A real glide would be shorter, perhaps by a quarter or more. That is still far beyond the 3–8 km of a steep descent.
- **The window boundary depends on two stand-ins.** The design-dive airspeed (403 kt, 1.0787 × the PS-derived operating airspeed) and the 10°/s roll rate are declared values; the certified V_D/M_D and the roll performance with ram-air-turbine hydraulics are not in the project's records. A higher true V_D would widen the window. A slower roll, more likely on ram-air-turbine power, would narrow it.
- **The bank angles come from the configurations.** The 76–89° banks are archived configuration values, not inferred from the data. A shallower bank fitting the same two readings would roll out sooner and leave a wider window.
- **The glide law zooms first.** The glide law (archived best lift-to-drag law with a 0.8–1.3 g band, amendment 002) trades excess speed for height first. The glides climb to 8.2–10.2 km and slow to 130–143 kt calibrated before settling. That is near the model's stall margin and is a property of the law, not a recommended technique.
- **No flare or ditching manoeuvre is modelled.** The contact speeds describe a wings-level glide meeting the sea.
- **Proxy use.** 41 of the 79 recovered trajectories spend part of the pull-up in the archived parabolic drag proxy (outside PS support). The proxy is dropped when the state returns inside support.
- **Shared data.** These are conditional model trajectories built on the same satellite measurements as the terminal refit and C120. They are not independent evidence, and no search-coverage classification is made.

## Audit trail

- **Failed control law (appendix):** the 001 smoke test used the archived best-glide law with no load-factor bound. It zoomed the aircraft to 10,560 m at 90 kt calibrated, on a near-ballistic arc, and the trajectory outlasted the 00:45 horizon. It was withdrawn before production (`RECOVERY_TASK_002.md`) and contributes no result.
- **Zero-recovery check:** continuing the archived law from the A006_TO250.F1/S03 start state reproduced the archived contact exactly (0 m, 0 s).
- **Mesh checks:** 26 cases (S03 at d = 0 and 10 on all 13 flights) gave the same outcome at 2, 1 and 0.5 s. The finest-pair contact differences are at most 0.017 m and 0.00003 s; the criteria were 500 m and 2 s. The per-flight largest-offset glide was the S03 recovery from 00:19:37 on every flight, so it is covered by the same checks.
- **Run counts (from exported rows):**
  - run A: 350 straight-ahead trajectories, 79 recovered;
  - run B: 182 heading-fan trajectories, all 91 at d = 0 recovered and all 91 at d = 10 not;
  - run C: 65 at a 2.0 g limit, recovered only from d = 0 (13 of 13);
  - mesh: 52 repeats;
  - exploratory 003X: 156 trajectories.
- **Charged time:** 3,451.0 s of recorded propagation (002: 2,457.8 s; 003X: 973.2 s; smoke tests: 20.0 s), against the 60,000 s ceiling.

## Files

- `recovery_runs.csv`: every trajectory with outcome, phase times, maxima, contact, arc offset, glide airspeed and height.
- `recovery_mesh_checks.csv`
- `exploratory_003x_runs.csv`
- `uncontrolled_arc_offsets.csv`
- `arc7_surface_ring.csv`
- Figures: `recovery_glide_map.png` and `recovery_window.png`.

## What this establishes under the model

The final satellite data don't rule out a recovery. Under the declared limits, though, it had to begin within about 2–5 seconds of the last transmission, while the aircraft was still in a steep, accelerating spiral. After that, the airspeed outruns any plausible airframe limit long before height runs out.

If a recovery did begin in that window, the end point is no longer tied to the arc. An unpowered glide could carry the aircraft 110–250 km in any direction, with the arc offset set mainly by the heading after recovery. That is far outside the 6–13 km offsets of the uncontrolled descents. The result is a range of possible outcomes, not a location.

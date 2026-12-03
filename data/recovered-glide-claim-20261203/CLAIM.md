# A second estimate: recovered glide from the southern branch

Prepared 3 December 2026 by the Claude thread that ran RECOVERY_GLIDE_002 (21 November 2026), for dating before the search reaches the area. This is that thread's own estimate. It is not the separate published estimate at 32.6°S, 95.7°E, which rests on different reasoning.

## Statement (conditional)

If the steep descent seen in the last two frequency readings was recovered within a few seconds of the final transmission (00:19:37 UTC), and the aircraft then glided without power and without turning, then under the project's terminal model it reached the sea south-east of the 7th arc:

- **Computed result (the model's output):** 35 glide endpoints at **38.04–38.46°S, 91.51–91.87°E**, centred on **38.31°S, 91.74°E**, 181–227 km from the aircraft's 00:19:29 position and 182–233 km outside the arc. These are upper bounds on glide reach, because the model carries no windmilling-engine drag.
- **Estimate (not modelled):** the same endpoints moved back toward their 00:19:29 positions to 75% of the computed distance, standing in for that missing drag. This gives **37.70–38.02°S, 91.25–91.53°E**, centred on **37.91°S, 91.42°E**, 138–177 km outside the arc. The 75% figure is this thread's assumption and has no model behind it.

The site does not assert that the aircraft glided. Without a recovery, the plainest reading of the final frequency readings is a steep descent ending 3–8 km from the 00:19:29 position, in seabed covered by the 2014–17 deep-tow search and, by the reported search widths, by the later Ocean Infinity searches.

## How the endpoints arise

- **Start states.** The 35 left-bank (E−) descents among the 70 that fit both final frequency readings by onset timing alone, from the Mach 0.78 terminal refit (13 flights, 36.7°S group). Each starts at its verified 0.5 s state at 00:19:37.
- **Recovery (declared 21 November, before results).** Starting at 00:19:37, the bank is rolled out at 10°/s, then the aircraft is pulled up at up to 2.5 g until its flight path is −4°. It then flies a wings-level best lift-to-drag glide limited to 0.8–1.3 g. Mach 0.96 or 1.0787 × the model's operating airspeed ends the trajectory as beyond the design dive limit. Pull-up completes at 6.1–8.0 km.
- **Direction.** No turn is commanded. The left-bank descents come out of the roll heading 139–143° true. Right-bank (E+) descents glide south to south-west instead (189–274°) and are not part of this estimate.
- **Timing condition.** Recovery succeeded for all 70 descents when started at 00:19:37. Started 5 s later, only 9 of 70 succeeded, none of them E−. Started 10 s or later, none did. The window is set by airspeed growth during the roll-out, not by height.

## Limits

- **The glide is long.** It needs a glide of 18–27 minutes, well beyond the eight-minute bound used elsewhere on the site.
- **The recovery window is tight** and depends on two stand-ins: the design-dive airspeed and the 10°/s roll rate. Certified values are not in the project records.
- **The bank angles are not data.** The 76–89° banks are archived configuration values, not inferred from the satellite data.
- **Only the 36.7°S group has a computed recovery.** The 35.7°S group was never run.
- **The coverage check is outside this package.** Whether the estimate box falls outside the documented deep-tow footprint is to be checked by the thread holding that footprint.
- **These are model outcomes on shared satellite data, not independent evidence.** They are a possible location, not a found aircraft.

## Withdrawn earlier point (for the Archive of Attempts)

Earlier on 3 December this thread proposed **35.71°S, 91.93°E**, a steep uncontrolled descent from the Mach 0.75 group. It was withdrawn the same day. That point lies on the arc inside the documented 2014–17 deep-tow footprint and within the 33–36°S stretch the Ocean Infinity searches covered again. Its argument for preferring 35.7°S over 36.7°S, a Dong Hai Jiu sonar outline, does not separate the groups, because both lie inside the main footprint.

## Package contents and verification

- `glide_endpoints_E-minus_35.csv`: one row per descent, giving the 00:19:29 position, computed contact (lat, lon, UTC, distance, arc offset from the model and from the ring polyline), final track, estimate point and its arc offset.
- `make_claim_tables.py`: builds that table from the source files below. It does not rerun the model.
- `source/`: the RECOVERY_GLIDE_002 outputs, unchanged:
  - the task declaration and amendment, the exploratory declaration and pilot record;
  - `recovery.py`, `REPORT.md`, `recovery_runs.csv` (all 649 trajectories), `recovery_mesh_checks.csv`, `uncontrolled_arc_offsets.csv`, `arc7_surface_ring.csv`, `exploratory_003x_runs.csv`, and the original `SHA256SUMS.txt`.
- **Integrity on 3 December.** Every data, code and declaration file matches its 21 November checksum. The two figure PNGs do not; the cloud and laptop copies match each other but not the 21 November list. The figures are drawn from `recovery_runs.csv`, so they are left out of this package and no result depends on them.
- **Not included.** The per-trajectory raw records (time histories) were held only in the cloud workspace and are gone. `recovery_runs.csv` keeps each trajectory's outcome, phase times, maxima, contact and record identifier.

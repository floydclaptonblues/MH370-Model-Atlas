# Fuel-exhaustion time against satellite timing in the cruise blanket (27 December 2026)

Question: if the blanket's flights are required to run out of fuel near 00:17:30 UTC as well as to fit the satellite timing,
is one flight, or one latitude, picked out? And what is the same in every flight that fits both?

Everything here is computed from two files already published on the Atlas: `../blanket_solutions.csv.gz` (21,788 timing
solutions of the fast model) and `../../check-2241-saved-20261224/BLANKET_2241_9963.csv` (the 22:41 comparison). No flight
was run and no setting of any model was changed. `scripts/blanket_fuel_timing_sweep.py` writes the tables;
`--check` recomputes them and compares.

## Method

The three windows (30 s, 60 s and 150 s either side of 00:17:30) were fixed before the counts were made, on 25 December 2026.
00:17:30 is the ATSB's estimate of when the second engine stopped, inferred from the 00:19:29 log-on. It is not a recording.

- Timing at 20:41, 21:41 and 00:11 is met by every blanket row by construction. The 22:41 timing was not used to make
  the blanket and is read from the saved comparison (inside or outside 43 microseconds).
- 00:19:29: each flight keeps the ground speed it had between 00:11:00 and fuel exhaustion and continues along its 00:11
  track for 509 seconds. Its distance from the 7th arc is measured against the published arc for 40,000 ft, and against the
  same arc redrawn for the flight's own height at 00:11 (same distance to the satellite). No slowing and no descent after
  fuel exhaustion is modelled. 8.5 km on the ground is used as the approximate equivalent of 43 microseconds.
- Invariants: taken over the 1,483 flights that are accepted, run out of fuel within 150 s of 00:17:30 and are inside the
  22:41 band. A quantity is listed as the same in every flight when its full range is within 3 per cent either side of its
  median (3 degrees for angles, half a degree for positions). That threshold was chosen after the spreads had been seen;
  the lowest, median and highest values are given so another threshold can be applied.

- Exact burn: a route is one 19:41 latitude, one level before 19:41 and one cruise level. Where two neighbouring flights on a
  route, 0.005 of Mach apart, run out of fuel either side of 00:17:30, the Mach number giving exactly 00:17:30 is found by
  straight-line interpolation. These are interpolated values, not computed flights. Calibrated airspeed comes from the
  Mach number and the cruise pressure by the standard relation for compressible flow.

## Files

| File | Contents |
|---|---|
| `SWEEP_BY_WINDOW.csv` | For each window: flights, status, 22:41 result, distance from the 7th arc at 00:19:29 against both arcs, Mach range, latitude range |
| `BY_LATITUDE_150S.csv` | The 150 s window by one-degree band of latitude where the track meets the 7th arc |
| `FUEL_TIMED_FLIGHTS_150S.csv` | The 1,537 flights of the 150 s window, one row each, keyed to the row of the blanket file |
| `INVARIANTS.csv` | Lowest, median and highest value of each quantity over the 1,483 flights, and over all blanket rows that have the quantity |
| `EXACT_BURN_BY_LEVEL.csv` | The exact-burn Mach number and calibrated airspeed by cruise level |
| `EXACT_BURN_ROUTES.csv` | One row per route with an exact-burn speed, with the two blanket rows it was interpolated between |
| `SUMMARY.json` | Supporting figures quoted on the page |

## Limits

- One route family (the blanket's: two turns, one Mach number, one climb at 19:41 or none) and the fast model, not the flight engine.
- Frequency is not used anywhere in the blanket.
- Fuel on board at 19:41 and the engines' burn are not known to the minute at exhaustion. The 150 s window is the widest
  of the three and still narrower than that uncertainty.
- The exact-burn airspeed depends on the fuel assumed on board at 19:41 and on the fast model's performance data, and applies
  to a steady cruise at one Mach number and one level after 19:41.
- Counts follow the density of the blanket's grid. They are not probabilities. No location is established.
- Distances are on a sphere of radius 6371.0088 km, as the published arc circle is.

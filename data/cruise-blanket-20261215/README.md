# Cruise blanket solve, 15 December 2026

Public extract. The page is [cruise-blanket.html](../../cruise-blanket.html).

| File | Contents |
|---|---|
| `blanket_solutions.csv.gz` | All 21,788 timing solutions, one row each: start on the 19:41 arc, cruise Mach, incoming and cruise level, the three solved commands (first turn, second-turn start, second-turn angle), positions at 20:41, 21:41 and 00:11, track and height at 00:11, fuel, lift margin, status and flags. |
| `by_speed.csv` | Accepted and possible solutions by cruise Mach, for starts inside the published 19:41 arrival range for that speed. |
| `SUMMARY.json` | The figures quoted on the page. |
| `blanket_overview.png` | The figure on the page. |
| `build_public_extract.py` | The script that wrote these files from the run's solution table. That table and the fast model's code are held in the project's private archive with the flight engine's records. |

## Columns worth explaining

- `status`: `accepted`; `possible` (within 80 kg of the fuel reserve or 0.003 of the lift limit, the fast model's resolution); `fuel ends before 00:11`; `beyond the lift limit`.
- `engine_fuel_above_reserve_0011_kg`: estimated engine fuel above the 6.8 kg reserve at 00:11.
- `fuel_event_utc_s_after_midnight`, `fuel_event_s_before_001929`: when engine fuel ends, if it does within the modelled cruise. Blank where it does not.
- `latitude_fuel_event`, `longitude_fuel_event`: the position at that fuel event. **Where the event time is blank (4,262 rows) this pair is the position at the end of the modelled cruise, about 30 minutes after 00:11 UTC, with engine fuel remaining. It is not a fuel-exhaustion position.** The latest recorded event is at 00:41:02.9 UTC. (Note added 23 December 2026; the table itself is unchanged.)
- `cruise_level_run_by_engine`: true for 25,661, 27,830, 29,987, 30,053, 31,946 and 33,985 ft.
- `speed_within_engine_runs`: true for Mach 0.67 to 0.78.
- `start_within_published_1941_range_for_speed`: the start latitude lies inside the stretch of the 19:41 ring crossed by the published arrivals at that speed.
- `turns_within_engine_search_ranges`: the solved commands lie inside the ranges the engine's own searches covered.
- `latitude_track_meets_reference_arc7`, `longitude_track_meets_reference_arc7`, `km_0011_to_arc7`: the cruise track at 00:11 carried on along its great circle to the circle fitted to the published 40,000 ft 7th arc (44.4701 degrees about 0.5327 N, 64.3347 E). A reference only: the descent is not modelled.
- `latitude_half_width_of_43us_band_deg`: how far the 00:11 latitude moves if each timing is allowed 43 microseconds either side.

## Scope

One route family: a first turn between 19:46 and 19:51, a second turn between 20:41 and 21:41, one Mach number, one climb at 19:41 or none. Timing at 20:41:05, 21:41:27 and 00:11:00 only. Frequency and the 22:41 measurement are not used. Positions are those of an airborne model aircraft; they are not impact positions, and counts are not probabilities.

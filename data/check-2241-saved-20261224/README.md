# 22:41 timing comparison of saved flights (published 24 December 2026)

Each table compares saved model flights with the timing measured at 22:41:22 UTC, which was not part of any of these experiments'
acceptance rules. The starting Mach 0.80-0.84 trials did fit the 22:41 frequency, and their set-up had prior exposure to the 22:41 timing.
The comparisons were made from saved states. No flight was rerun for this release.

| File | Flights | Result |
|---|---|---|
| `BLANKET_2241_9963.csv` | The 9,963 accepted or possible fast-model solutions of the cruise blanket solve, keyed to the row number in the published solutions table | 7,948 within 43 microseconds, 2,015 outside. The 11,825 solutions rejected for fuel or lift have no comparison. |
| `TASK042_2241_523.csv` | The 523 saved trials of the starting Mach 0.80-0.84 study | 56 within, 463 outside, 4 ended before 22:41. Of the 238 trials eligible under the study's own conditions, 39 are within. Five states are taken from the geometry mesh, the rest from saved scored states. |
| `CONTINUATION_2241_89.csv` | The 89 accepted flights of the 74-arrival continuation | 66 within, 23 outside. Values are the saved result of that run; they are not a separate full-step and half-step comparison. |
| `SECOND_GROUP_PARENTS_2241_130.csv` | The 130 parent flights of the second-group test, with the comparison each inherits from the 266-flight and LRC assessments | 123 meet the timing, 4 outside, 3 not assessed. No new comparison was made. |
| `BLANKET_ENGINE_CHECK_200.csv` | A stratified sample of 200 blanket solutions flown in the full flight engine | Engine and fast model give the same 22:41 outcome in all 200; largest difference in timing residual 0.026 microseconds. A check on the fast model, not 200 further flights. |
| `BLANKET_BOUNDARY_CHECK_18.csv` | 18 solutions closest to the 43 microsecond limit | One changes side between the engine and the fast model. |

## Reading these tables
- A residual is the model's timing minus the measured timing, in microseconds. Frequency residuals are diagnostic only; for TASK042 they are saved, uncalibrated values.
- 43 microseconds is the band the project uses for the cruise timing measurements.
- These comparisons were made after the flights existed and after earlier 22:41 comparisons had been seen. They are retrospective, not a blind test.
- Meeting the 22:41 timing shows consistency with one more measurement. It does not confirm a route, and it was not part of any of these experiments' acceptance rules. Counts are not probabilities, and no location follows from them.

Not included: recorded source values, calibration constants, and any flight from the project's private studies.

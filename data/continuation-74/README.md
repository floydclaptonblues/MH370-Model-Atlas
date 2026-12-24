# Two-turn continuation of 74 arrivals (25-27 November 2026)

Cleared public extract used by the unified flight grid. Full flight engine.

| File | Content |
|---|---|
| `CONFIGURATIONS_280.csv` | The 280 tested configurations: arrival, Mach at 19:41, starting and cruise pressure level, the ending of the left and right first-turn searches, and the number of distinct accepted flights. |
| `ACCEPTED_FLIGHTS_89.csv` | The 89 distinct accepted cruise flights: commands, positions at 19:41, 20:41, 21:41 and 00:11, fuel at 00:11, and the fuel-exhaustion time and position where one is recorded. |
| `END_STATES_001937.csv` | The 1,608 end-of-flight responses that reached 00:19:37 UTC, of 4,314 computed for 32 parent flights: bank, onset, whether compatible with the final transmissions, position and height. One row per response of each shared response map. |

Acceptance rule: a flight meets the timing bands at 20:41, 21:41 and 00:11 UTC with model support and engine fuel at 00:11. The 22:41 measurement was not used. "None in the completed search" describes the searched range only.

Not included: timing and frequency residual columns, the 22:41 comparison columns, free-text stop details, and the per-response state vectors. The original tables are the project's public copies; these files are column subsets of them, with no value changed (end-state positions rounded to four decimals).

Positions are conditional airborne model states, not crash locations. Counts are not probabilities.

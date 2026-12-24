# Final-transmission test of the 130-flight second group (24-27 November 2026)

Cleared public extract used by the unified flight grid. Full flight engine.

| File | Content |
|---|---|
| `PARENTS_130.csv` | The 130 parent flights (90 from the 108-arrival cruise catalogue, 40 from the LRC pilot) with starting Mach, starting pressure altitude and cruise treatment, joined by exact identifier to tables already published on this site. Derived join; no new computation. |
| `END_STATES_001937.csv` | The 5,925 end-of-flight responses that reached 00:19:37 UTC, of 16,284 computed in 118 shared response maps: bank, onset, whether compatible with the final transmissions, position and height. |

Equivalent parent flights share one response map. A map is listed once, under its representative flight, with the number of flights sharing it; its rows are not separate results for each member. These parents are already rows of the grid, so this set adds end states, not rows.

Not included: timing and frequency residual columns, free-text stop details and state vectors.

Positions are conditional airborne model states, not crash locations. Counts are not probabilities.

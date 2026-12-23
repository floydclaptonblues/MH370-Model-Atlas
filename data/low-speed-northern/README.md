# Low-speed cruise runs, Mach 0.590 to 0.650

Two tables, one row per tested combination of arrival, commanded Mach and climb start.

- `NORTHERN_CLOSING_CONFIGURATION_RESULTS.csv`: the northern closing run of 3 November 2026. 25 combinations, Mach 0.590 to 0.625, for the descending arrival. 11 returned compatible flights (Mach 0.610 to 0.625). 13 keep engine fuel after the final transmissions: all nine at Mach 0.590 to 0.605, and one each at 0.610, 0.615, 0.620 and 0.625. 1 (Mach 0.615) has no compatible response in the completed map.
- `BELOW_MACH065_CONFIGURATION_RESULTS.csv`: the below-Mach-0.65 run. 28 combinations, Mach 0.630 to 0.650, for two arrivals. 15 returned compatible flights, 12 keep engine fuel after the final transmissions, 1 has no compatible response in the completed map.

A flight that still has engine fuel after the final transmissions lies outside the terminal response that was studied. It is not shown to be impossible.

The tables are copied unchanged from the project's working record (`reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/CONFIGURATION_RESULTS.csv` at revision `2f6bcbbf`, and `reports/diagnostic/POST1941_BELOW_MACH065_NORTHERN/CONFIGURATION_RESULTS.csv` at revision `c4d2dddd`). Before publication each column was checked: the tables hold configuration names, commanded speed, climb start, counts of flights and responses, the time of fuel exhaustion relative to 00:19:29 UTC, outcome classes and the latitude and longitude range of compatible model states. They hold no recorded satellite value and no calibration constant.

Positions are conditional airborne model states, not crash locations. Counts are not probabilities.

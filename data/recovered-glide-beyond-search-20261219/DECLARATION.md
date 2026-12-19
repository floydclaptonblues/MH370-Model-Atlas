# Recovered glide beyond the searched ground (declared before computing). Claude, 19 Dec 2026, 01:10 CST.
Asked by Ryan: the searched ground near the arc makes a recovered glide the best remaining possibility; where would it end?
Inputs (all published on the Atlas): the 3,245 end states at 00:19:37 that pass every published test (combined endings, all_tested_end_states.csv);
the GA deep-tow footprint and Go Phoenix outline (ga_phase2_display_subset.geojson); the corrected 7th arc (40,000 ft line).
Glide: pull-out costs 1.5 km of height; then L/D 15, 17, 19 from the remaining height; still air (wind not modelled).
Direction: along track (track at 00:19:37 +-45 deg, every 5 deg) as the main case; forward half (+-90) as sensitivity.
Searched (any of): GA deep-tow footprint or Go Phoenix outline; OI 2018 as reported, 25-36 S within 22 nmi (40.7 km) of the arc;
OI 2025-26 as reported, 33-36 S within 50 nmi (92.6 km) of the arc. Reported bands are schematic; data gaps are not modelled.
Output: where the unsearched endpoints fall, by latitude and distance beyond the arc; two weightings (each state equal; each run set equal).
Counts of endpoints are not probabilities. Nothing private is used.

## Addendum 19 Dec 2026, 10:30 CST (before computing): wind modelled
Ryan: without wind it is not acceptable. Rerun with ERA5 (the engine's validated cache: hourly, 0.25 deg, 27 pressure levels, 45 S-15 N, 80-115 E).
Each glide: 10 s reaction at the 00:19:37 state (track held), pull-out at 2 g (height loss from speed and dive angle; ground speed taken as
200 m/s where not stored, all 3,060 states), then layers of 150 m: true airspeed from 215 kn EAS and the local density, air heading fixed
(track at 00:19:37 + offset), wind interpolated in time, latitude, longitude and pressure at the aircraft's current position and time.
L/D 15, 17, 19. Searched ground and outputs as above. The no-wind run is kept as the comparison.

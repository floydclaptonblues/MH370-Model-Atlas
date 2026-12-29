# BFO error map, 29 December 2026

Data behind `bfo-error-map.html`. The page asks which parts of the satellite timing arcs still fit the five hourly frequency readings (19:41 to 00:11 UTC) if ordinary frequency errors were present. These are what-if settings. Nothing here shows that any error happened. Fuel is not checked for any setting, and no aircraft location is established.

## Files

- `BFO_ERROR_CASES_7TH_ARC.csv`: for 21 settings, the best crossing of the 7th arc, its one-standard-deviation and 90 per cent ranges, the misfit, the mean ground speed needed, and the lowest misfit found north of 18 N. South latitudes are negative.
- `BFO_FIT_ALONG_ARCS.csv`: for the same settings, the misfit and brightness at places along each arc. Every value is the fit of a whole path through that place, not of one reading alone.
- `BFO_REACH_OF_ALL_ERRORS.csv`: at each place, the lowest misfit that any mix of the eight errors inside their limits can give, the mix that gives it, and the ground speed needed, for a scatter of 4.3 Hz and of 7 Hz. No likelihood is placed on the errors.
- `map-data.js`: what the page loads. Published satellite states, timing and frequency values, the size of each error at the five readings, the coastline (Natural Earth), and the best crossings of 400 random mixes.

## Limits on the errors, fixed before any place on the map was computed

| Error | Limits | Basis |
|---|---|---|
| Fixed offset after the 18:25 restart | -5 to +13 Hz | beyond these the five readings no longer fit |
| Offset misread at the gate | -2 to +2 Hz | spread of whole-hertz readings before departure |
| Oscillator drift, 18:28 to 00:19 | -6 to +6 Hz | assumed, 1 Hz an hour |
| Scale of the terminal's Doppler correction | -0.6 to +0.6 per cent | 17:07 reading on a known track |
| Ground speed sent to the terminal | 0 to 2 knots, 84.4 minute swing | assumed |
| Climb or descent left out | -100 to +100 ft/min | assumed |
| Perth reference record after 21:20 | -7 to +7 Hz | tolerance of the last check that night |
| Clock of that record | -5 to +5 minutes | assumed |

## Method in brief

The smoothest ground path that meets the five timing arcs between 330 and 520 knots over the ground, at 35,000 ft, starting within reach of the last radar area. Misfit is the sum of squared differences divided by their scatter (29 microseconds in timing, 4.3 or 7 Hz in frequency) plus costs for turning (5 degrees) and changing speed (10 knots). Brightness = exp(-(misfit - reference)/2), where the reference is the best misfit with no added error, or the current best if lower. Wind does not enter, because frequency depends on ground speed and track. It matters for airspeed and fuel, which are not worked out here.
